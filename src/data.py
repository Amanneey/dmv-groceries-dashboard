"""Pemuatan dan preprocessing data. Mengikuti notebook utama bagian 1 (sel 1.1 sampai 1.5)."""
import io

import numpy as np
import pandas as pd
import streamlit as st

from .config import DATA_CANDIDATES, FEATURES, REF_DATE


def find_data_file():
    return next((p for p in DATA_CANDIDATES if p.exists()), None)


def parse_dates(s):
    """Format utama dd-mm-yyyy, cadangan dayfirst untuk format lain (notebook 1.2)."""
    s = s.astype(str).str.strip()
    d = pd.to_datetime(s, format="%d-%m-%Y", errors="coerce")
    bad = d.isna()
    if bad.any():
        d.loc[bad] = pd.to_datetime(s[bad], errors="coerce", dayfirst=True)
    return d


@st.cache_data(show_spinner="Memuat dan membersihkan data...")
def load_clean(raw: bytes):
    """Kembalikan data transaksi bersih dan log preprocessing."""
    df = pd.read_csv(io.BytesIO(raw))
    df.columns = df.columns.str.strip()
    n_raw = len(df)
    n_missing = int(df.isna().sum().sum())
    df["Date"] = parse_dates(df["Date"])
    n_bad = int(df["Date"].isna().sum())
    df = df.dropna(subset=["Member_number", "Date", "itemDescription"])
    df["itemDescription"] = df["itemDescription"].astype(str).str.strip().str.lower()
    key = ["Member_number", "Date", "itemDescription"]
    n_dup = int(df.duplicated(key).sum())
    df = df.drop_duplicates(key).reset_index(drop=True)
    # transaction ID = kombinasi (anggota, tanggal)
    df["tid"] = df.groupby(["Member_number", "Date"]).ngroup()
    log = {"raw": n_raw, "missing": n_missing, "bad_date": n_bad, "dup": n_dup, "clean": len(df),
           "date_min": df["Date"].min(), "date_max": df["Date"].max()}
    return df, log


@st.cache_data(show_spinner=False)
def make_basket(df):
    """Matriks keranjang biner N transaksi x 167 produk (notebook 1.4)."""
    return pd.crosstab([df["Member_number"], df["Date"]], df["itemDescription"]).astype(bool)


@st.cache_data(show_spinner=False)
def make_features(df):
    """Fitur anggota: recency (acuan 31-12-2015), frequency, total_items, unique_items (notebook 1.5)."""
    tx = df.groupby(["Member_number", "Date"]).size().rename("n_items").reset_index()
    f = tx.groupby("Member_number").agg(last_date=("Date", "max"), frequency=("Date", "size"),
                                        total_items=("n_items", "sum"))
    f["recency"] = (pd.Timestamp(REF_DATE) - f["last_date"]).dt.days
    f["unique_items"] = df.groupby("Member_number")["itemDescription"].nunique()
    return f[FEATURES]


@st.cache_data(show_spinner=False)
def overview_stats(df):
    basket = make_basket(df)
    size = basket.sum(axis=1)
    n = len(basket)
    counts = basket.sum().sort_values(ascending=False)
    cum = counts.cumsum() / counts.sum()
    tx_dates = pd.Series(basket.index.get_level_values("Date"))
    monthly = tx_dates.dt.to_period("M").value_counts().sort_index()
    return {
        "members": int(df["Member_number"].nunique()),
        "transactions": n,
        "products": int(df["itemDescription"].nunique()),
        "avg_items": float(size.mean()),
        "median_items": float(size.median()),
        "basket_groups": pd.Series({"1 produk": int((size == 1).sum()), "2 produk": int((size == 2).sum()),
                                    "≥ 3 produk": int((size >= 3).sum())}),
        "product_counts": counts,
        "product_support": counts / n,
        "n80": int((cum < 0.8).sum() + 1),
        "monthly": monthly,
    }


def member_history(df, member):
    h = (df[df["Member_number"] == member].sort_values("Date").groupby("Date")["itemDescription"]
         .agg(lambda x: ", ".join(sorted(x))).reset_index())
    h["n"] = h["itemDescription"].str.count(",") + 1
    return h


def nan_safe(x):
    return None if x is None or (isinstance(x, float) and np.isnan(x)) else x
