"""Market basket analysis. Prosedur identik dengan notebook utama 4.1 sampai 4.3:
frequent itemset (Apriori/FP-Growth, tanpa batas max_len), association_rules dengan lift >= 1,
uji chi-square 2x2 tanpa koreksi kontinuitas, dan koreksi FDR Benjamini-Hochberg atas seluruh aturan."""
import time

import numpy as np
import pandas as pd
import streamlit as st
from mlxtend.frequent_patterns import apriori, association_rules, fpgrowth
from scipy.stats import chi2_contingency

from .config import ALPHA, MIN_LIFT_FAMILY
from .data import make_basket

ALGOS = {"Apriori": apriori, "FP-Growth": fpgrowth}


def bh_fdr(p):
    """q-value Benjamini-Hochberg (sama dengan fungsi bh_fdr di notebook)."""
    p = np.asarray(p, float)
    out = np.full_like(p, np.nan)
    ok = ~np.isnan(p)
    if ok.sum() == 0:
        return out
    pv = p[ok]
    n = len(pv)
    o = np.argsort(pv)
    q = np.minimum.accumulate((pv[o] * n / np.arange(1, n + 1))[::-1])[::-1]
    r = np.empty(n)
    r[o] = np.clip(q, 0, 1)
    out[ok] = r
    return out


def chi_p(n, nab, na, nb):
    t = np.array([[nab, na - nab], [nb - nab, n - na - nb + nab]], float)
    if (t < 0).any() or (t.sum(0) == 0).any() or (t.sum(1) == 0).any():
        return np.nan
    return chi2_contingency(t, correction=False)[1]


@st.cache_data(show_spinner="Menjalankan mining frequent itemset...")
def mine(df, min_support, algo):
    basket = make_basket(df)
    t0 = time.perf_counter()
    fi = ALGOS[algo](basket, min_support=min_support, use_colnames=True)
    secs = time.perf_counter() - t0
    return fi, secs


@st.cache_data(show_spinner="Mengukur waktu komputasi (5 ulangan)...")
def benchmark(df, min_support, repeats=5):
    """Ulangi prosedur notebook 4.2: tiap algoritma dijalankan 5 kali, dilaporkan rata-rata dan SD."""
    basket = make_basket(df)
    res = {}
    for name, fn in ALGOS.items():
        ts = []
        for _ in range(repeats):
            t0 = time.perf_counter()
            fi = fn(basket, min_support=min_support, use_colnames=True)
            ts.append(time.perf_counter() - t0)
        res[name] = (fi, float(np.mean(ts)), float(np.std(ts)))
    same = ({frozenset(x) for x in res["Apriori"][0]["itemsets"]}
            == {frozenset(x) for x in res["FP-Growth"][0]["itemsets"]})
    table = pd.DataFrame({"Algoritma": list(res), "Frequent itemsets": [len(v[0]) for v in res.values()],
                          "Rata-rata (detik)": [v[1] for v in res.values()],
                          "SD (detik)": [v[2] for v in res.values()]})
    return table, same


@st.cache_data(show_spinner="Membentuk aturan asosiasi dan uji signifikansi...")
def make_rules(fi, n_tx):
    """Aturan dengan lift >= 1 beserta p-value chi-square dan q-value BH."""
    cols = ["Jika membeli", "Maka membeli", "support", "confidence", "lift", "leverage", "conviction",
            "n_AB", "p_value", "q_BH", "signifikan"]
    if fi.empty or not (fi["itemsets"].map(len) > 1).any():
        return pd.DataFrame(columns=cols)
    try:
        r = association_rules(fi, num_itemsets=n_tx, metric="lift", min_threshold=MIN_LIFT_FAMILY)
    except TypeError:  # mlxtend versi lama
        r = association_rules(fi, metric="lift", min_threshold=MIN_LIFT_FAMILY)
    if r.empty:
        return pd.DataFrame(columns=cols)
    r = r.copy()
    r["n_AB"] = (r["support"] * n_tx).round().astype(int)
    r["p_value"] = [chi_p(n_tx, a, b, c) for a, b, c in
                    zip(r["n_AB"], (r["antecedent support"] * n_tx).round(), (r["consequent support"] * n_tx).round())]
    r["q_BH"] = bh_fdr(r["p_value"].values)
    r["signifikan"] = r["q_BH"] < ALPHA
    r["Jika membeli"] = r["antecedents"].map(lambda x: ", ".join(sorted(x)))
    r["Maka membeli"] = r["consequents"].map(lambda x: ", ".join(sorted(x)))
    r = r[cols].replace([np.inf, -np.inf], np.nan)
    return r.sort_values("lift", ascending=False).reset_index(drop=True)


def default_rules(df, n_tx):
    """Konfigurasi penelitian: min support 0,2%. Itemset Apriori = FP-Growth (notebook 4.2),
    sehingga Apriori dipakai untuk ringkasan karena hasilnya identik."""
    fi, _ = mine(df, 0.002, "Apriori")
    return fi, make_rules(fi, n_tx)


@st.cache_data(show_spinner=False)
def lift_matrix(df, top_n=15):
    """Lift pasangan antar produk teratas: L = C * N / (n_i n_j) (notebook 4.3)."""
    basket = make_basket(df)
    top = basket.mean().sort_values(ascending=False).head(top_n).index
    B = basket[top].astype(int).values
    C = B.T @ B
    n_i = np.diag(C).astype(float)
    L = C * len(basket) / np.outer(n_i, n_i)
    np.fill_diagonal(L, np.nan)
    return pd.DataFrame(L, index=top, columns=top), pd.DataFrame(C, index=top, columns=top)
