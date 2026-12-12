"""Groceries Analytics: dashboard Final Project Data Mining dan Visualisasi.
Jalankan: streamlit run app.py  (Groceries_dataset.csv berada di folder yang sama)."""
import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))   # agar paket src/ dan views/ selalu ditemukan
st.set_page_config(page_title="Groceries Analytics", page_icon="🛒", layout="wide",
                   initial_sidebar_state="expanded")

from src import association, clustering, ui  # noqa: E402
from src.config import FEATURES_DEFAULT, K_DEFAULT, SEG_ORDER, fnum  # noqa: E402
from src.data import find_data_file, load_clean, make_features, overview_stats  # noqa: E402
from views import member, mba, notes, overview, segmentation  # noqa: E402

VIEWS = {"overview": overview, "mba": mba, "seg": segmentation, "member": member, "notes": notes}


def get_raw_bytes():
    path = find_data_file()
    if path is not None:
        return path.read_bytes()
    if "raw_upload" in st.session_state:
        return st.session_state["raw_upload"]
    ui.note("File <b>Groceries_dataset.csv</b> tidak ditemukan di folder aplikasi. Unggah file tersebut.",
            "triangle-alert")
    up = st.file_uploader("Unggah Groceries_dataset.csv", type="csv")
    if up is None:
        st.stop()
    st.session_state["raw_upload"] = up.getvalue()
    return st.session_state["raw_upload"]


def build_context():
    df, log = load_clean(get_raw_bytes())
    stats = overview_stats(df)
    feat = make_features(df)
    fi_def, rules_def = association.default_rules(df, stats["transactions"])
    cols = tuple(FEATURES_DEFAULT)
    km = clustering.run_cluster(feat, cols, K_DEFAULT, "K-Means")
    wd = clustering.run_cluster(feat, cols, K_DEFAULT, "Ward")
    ari, _ = clustering.compare_methods(feat, cols, K_DEFAULT)
    seg_default = clustering.segment_series(feat, km)
    seg_pct = (seg_default.value_counts(normalize=True) * 100).reindex(SEG_ORDER).fillna(0)
    k_table = clustering.k_selection(feat, cols)
    n_sig = int(rules_def["signifikan"].sum()) if len(rules_def) else 0
    audit = {
        "Baris mentah": log["raw"], "Duplikat dihapus": log["dup"], "Baris bersih": log["clean"],
        "Anggota": stats["members"], "Transaksi": stats["transactions"], "Produk unik": stats["products"],
        "Rata-rata item/transaksi": stats["avg_items"],
        "Transaksi 2 produk (%)": stats["basket_groups"]["2 produk"] / stats["transactions"] * 100,
        "Produk penutup 80% item": stats["n80"], "Frequent itemsets (0,2%)": len(fi_def),
        "Aturan lift ≥ 1": len(rules_def), "Aturan signifikan (q < 0,05)": n_sig,
        "Lift maksimum": rules_def["lift"].max() if len(rules_def) else None,
        "Silhouette K-Means (K=3)": km["metrics"]["silhouette"], "Silhouette Ward (K=3)": wd["metrics"]["silhouette"],
        "Davies-Bouldin (K=3)": km["metrics"]["db"], "Calinski-Harabasz (K=3)": km["metrics"]["ch"],
        "ARI K-Means vs Ward": ari,
        "Klaster Aktif (%)": seg_pct["Aktif"], "Klaster Reguler (%)": seg_pct["Reguler"],
        "Klaster Tidak aktif (%)": seg_pct["Tidak aktif"],
    }
    return {"df": df, "log": log, "stats": stats, "feat": feat, "fi_def": fi_def, "rules_def": rules_def,
            "seg_default": seg_default, "seg_pct": seg_pct, "km_default": km, "audit": audit,
            "k_table": k_table[k_table["Metode"] == "K-Means"].set_index("K")}


ui.inject_css()
ui.sidebar()
ctx = build_context()
ui.header(ctx["log"])

s = ctx["stats"]
ui.kpi_row([
    ("users", "Total Anggota", fnum(s["members"])),
    ("shopping-cart", "Total Transaksi", fnum(s["transactions"])),
    ("package", "Produk Unik", fnum(s["products"])),
    ("chart-column", "Rata-rata Item per Transaksi", fnum(s["avg_items"], 2)),
])

p1, p2 = st.columns(2)
with p1, st.container(key="card_p_mba"):
    r = ctx["rules_def"]
    top = (r.iloc[0]["Jika membeli"], r.iloc[0]["Maka membeli"], r.iloc[0]["lift"]) if len(r) else ("-", "-", 0)
    ui.mba_panel(int(r["signifikan"].sum()) if len(r) else 0, len(r), len(ctx["fi_def"]),
                 r["q_BH"].min() if len(r) else 1.0, top)
with p2, st.container(key="card_p_seg"):
    pr, nm = ctx["km_default"]["profile"], ctx["km_default"]["names"]
    ui.seg_panel(ctx["seg_pct"], {nm[c]: (pr.loc[c, "anggota"], pr.loc[c, "recency"], pr.loc[c, "frequency"])
                                  for c in pr.index}, s["members"], K_DEFAULT)

ui.hnav()
VIEWS[ui.current_page()].render(ctx)
