"""Halaman Overview: tren transaksi, distribusi ukuran keranjang, produk terlaris, temuan utama."""
import streamlit as st

from src import charts, ui
from src.charts import PLOT_CONFIG
from src.config import fnum, fpct


def findings_text(ctx):
    rules, seg_pct, stats = ctx["rules_def"], ctx["seg_pct"], ctx["stats"]
    n_rules, n_sig = len(rules), int(rules["signifikan"].sum()) if len(rules) else 0
    if n_sig == 0:
        mba = (f"Dari {n_rules} aturan asosiasi dengan lift ≥ 1 (min support 0,2%), tidak ada yang signifikan "
               f"setelah koreksi FDR Benjamini-Hochberg (q-value terkecil {fnum(rules['q_BH'].min(), 3)}). "
               f"Lift tertinggi hanya {fnum(rules['lift'].max(), 2)}, sehingga asosiasi antarproduk tergolong lemah.")
    else:
        mba = f"{n_sig} dari {n_rules} aturan asosiasi signifikan setelah koreksi FDR."
    seg = (f"Segmentasi K-Means (K = 3) menghasilkan tiga kelompok anggota: Aktif {fnum(seg_pct['Aktif'], 1)}%, "
           f"Reguler {fnum(seg_pct['Reguler'], 1)}%, dan Tidak aktif {fnum(seg_pct['Tidak aktif'], 1)}%.")
    conc = f"Sebanyak {stats['n80']} dari {stats['products']} produk sudah menutup 80% item terjual."
    return f"{mba} {seg} {conc}"


def render(ctx):
    stats = ctx["stats"]
    c1, c2, c3 = st.columns([48, 30, 22])
    with c1, st.container(key="card_trend"):
        head, ctl = st.columns([3, 2])
        with head:
            ui.card_title("Tren Transaksi per Bulan", "Jumlah transaksi (anggota × tanggal) dari tanggal aktual")
        with ctl:
            mode = st.segmented_control("Tampilan tren", ["Per tahun", "24 bulan"], default="Per tahun",
                                        key="trend_mode", label_visibility="collapsed") or "Per tahun"
        st.plotly_chart(charts.trend_chart(stats["monthly"], mode), config=PLOT_CONFIG, width="stretch",
                        key="ch_trend")
    with c2, st.container(key="card_basket"):
        ui.card_title("Distribusi Ukuran Keranjang", f"Rata-rata {fnum(stats['avg_items'], 2)} produk per transaksi")
        st.plotly_chart(charts.basket_donut(stats["basket_groups"]), config=PLOT_CONFIG, width="stretch",
                        key="ch_basket")
    with c3, st.container(key="card_top"):
        n = st.session_state.get("top_n", 8)
        ui.card_title("Produk Terlaris", "% transaksi yang memuat produk", right=f"Top {n}")
        st.plotly_chart(charts.top_products(stats["product_support"], stats["product_counts"], n),
                        config=PLOT_CONFIG, width="stretch", key="ch_top")
        st.slider("Jumlah produk ditampilkan", 5, 30, 8, key="top_n")

    with st.container(key="banner"):
        left, right = st.columns([5, 1], vertical_alignment="center")
        with left:
            st.markdown(f"""<div class="bn"><div class="ic">{ui.icon("lightbulb", 20, "#501526")}</div>
                <div><div class="t">Temuan Utama</div><p>{findings_text(ctx)}</p></div></div>""",
                        unsafe_allow_html=True)
        with right:
            st.button("Lihat Detail Analisis", key="banner_btn", on_click=ui.go_to, args=("mba",), width="stretch")
