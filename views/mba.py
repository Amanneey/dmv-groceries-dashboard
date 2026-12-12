"""Halaman Market Basket Analysis: filter, KPI, tabel aturan, scatter, heatmap lift, perbandingan algoritma."""
import math

import pandas as pd
import streamlit as st

from src import association, charts, ui
from src.charts import PLOT_CONFIG
from src.config import NOTEBOOK_TIMING, fnum, fpct

SUP_OPTS = [round(0.2 + 0.1 * i, 1) for i in range(19)]
LIFT_OPTS = [round(1 + 0.01 * i, 2) for i in range(101)]
SORT_COLS = {"Lift": "lift", "Support": "support", "Confidence": "confidence", "p-value": "p_value",
             "q-value BH": "q_BH"}


DEC = {"Support (%)": 3, "Confidence (%)": 2, "Lift": 3, "p-value": 4, "q-value BH": 4}


def localize(t):
    """Format desimal koma untuk tampilan (pengurutan sudah dilakukan pada nilai numerik)."""
    out = t.copy()
    for c, d in DEC.items():
        if c in out:
            out[c] = out[c].map(lambda v: fnum(v, d))
    return out


def rules_table(view):
    t = pd.DataFrame({
        "Jika membeli": view["Jika membeli"], "Maka membeli": view["Maka membeli"],
        "Support (%)": (view["support"] * 100).round(3), "Confidence (%)": (view["confidence"] * 100).round(2),
        "Lift": view["lift"].round(3), "p-value": view["p_value"].round(4), "q-value BH": view["q_BH"].round(4),
        "Transaksi": view["n_AB"], "Status": view["signifikan"].map({True: "Signifikan", False: "Tidak signifikan"}),
    })
    return t.reset_index(drop=True)


def render(ctx):
    df, n_tx = ctx["df"], ctx["stats"]["transactions"]

    with st.container(key="card_mba_filter"):
        ui.card_title("Filter Analisis", "Setiap perubahan menghitung ulang itemset, aturan, KPI, tabel, dan grafik")
        f1, f2, f3, f4 = st.columns([1.2, 1.6, 1.6, 1.2], vertical_alignment="bottom")
        algo = f1.segmented_control("Algoritma", ["Apriori", "FP-Growth"], default="FP-Growth", key="mba_algo") \
            or "FP-Growth"
        min_sup = f2.select_slider("Minimum support", SUP_OPTS, 0.2, key="mba_sup",
                                   format_func=lambda v: fnum(v, 1) + "%") / 100
        min_lift = f3.select_slider("Minimum lift", LIFT_OPTS, 1.0, key="mba_lift", format_func=lambda v: fnum(v, 2))
        only_sig = f4.checkbox("Hanya aturan signifikan", key="mba_sig", help="q-value BH < 0,05")

    fi, secs = association.mine(df, round(min_sup, 4), algo)
    rules = association.make_rules(fi, n_tx)
    view = rules[rules["lift"] >= min_lift] if len(rules) else rules
    if only_sig and len(view):
        view = view[view["signifikan"]]
    n_sig = int(rules["signifikan"].sum()) if len(rules) else 0

    ui.kpi_row([
        ("layers", "Frequent itemsets", fnum(len(fi)), f"min support {fnum(min_sup * 100, 1)}% · {algo}"),
        ("git-compare", "Aturan asosiasi", fnum(len(view)), f"dari {fnum(len(rules))} aturan dengan lift ≥ 1"),
        ("circle-check", "Aturan signifikan", fnum(n_sig), "q-value BH < 0,05"),
        ("clock", "Waktu komputasi", fnum(secs, 3) + " s", "satu kali jalan di server ini"),
    ])
    if len(rules) == 0:
        ui.note("Tidak ada aturan dengan lift ≥ 1 pada minimum support ini. Turunkan minimum support untuk melihat "
                "aturan.", "info")
    elif n_sig == 0:
        ui.note(f"<b>Tidak ada aturan yang signifikan setelah koreksi FDR</b> (q-value terkecil "
                f"{fnum(rules['q_BH'].min(), 3)}). Pasangan dengan lift tertinggi sebaiknya dianggap hipotesis "
                "untuk diuji lebih lanjut, bukan dasar keputusan bundling.", "triangle-alert")
    else:
        ui.note(f"{n_sig} aturan tetap signifikan setelah koreksi FDR Benjamini-Hochberg.", "circle-check")

    with st.container(key="card_rules"):
        ui.card_title("Tabel Aturan Asosiasi", "Satu pasangan produk menghasilkan dua aturan (dua arah) dengan lift "
                      "dan p-value yang sama", right=f"{fnum(len(view))} aturan")
        t = rules_table(view) if len(view) else pd.DataFrame()
        s1, s2, s3, s4 = st.columns([2.2, 1.2, 1, 0.9], vertical_alignment="bottom")
        q = s1.text_input("Cari produk", key="mba_q", placeholder="mis. sausage")
        sort_by = s2.selectbox("Urutkan", list(SORT_COLS), key="mba_sort")
        asc = s3.segmented_control("Arah", ["Turun", "Naik"], default="Turun", key="mba_dir") == "Naik"
        size = s4.selectbox("Baris/halaman", [10, 25, 50], key="mba_size")
        if len(t):
            if q:
                m = (t["Jika membeli"].str.contains(q, case=False, regex=False)
                     | t["Maka membeli"].str.contains(q, case=False, regex=False))
                t = t[m]
            col = {"lift": "Lift", "support": "Support (%)", "confidence": "Confidence (%)", "p_value": "p-value",
                   "q_BH": "q-value BH"}[SORT_COLS[sort_by]]
            t = t.sort_values(col, ascending=asc, kind="mergesort").reset_index(drop=True)
        n_pages = max(1, math.ceil(len(t) / size))
        # kunci widget ikut filter, sehingga halaman kembali ke 1 setiap kali filter berubah
        sig_now = abs(hash((algo, round(min_sup, 4), min_lift, only_sig, q, sort_by, asc, size))) % 10**8
        p1, p2, p3 = st.columns([1, 3, 1.2], vertical_alignment="center")
        page = p1.number_input("Halaman", 1, n_pages, 1, key="mba_page") if n_pages > 1 else 1
        if len(t):
            lo = (page - 1) * size
            st.dataframe(localize(t.iloc[lo:lo + size]), hide_index=True, width="stretch",
                         height=min(38 + 35 * min(size, len(t) - lo), 420))
            p2.markdown(f'<div class="cap">Menampilkan baris {lo + 1}–{min(lo + size, len(t))} dari {len(t)} · '
                        f'halaman {page} dari {n_pages}</div>', unsafe_allow_html=True)
            with p3, st.container(key="dl"):
                st.download_button("Unduh CSV", t.to_csv(index=False).encode("utf-8"), "aturan_asosiasi.csv",
                                   "text/csv", key="dl_rules", width="stretch")
        else:
            st.info("Tidak ada aturan yang memenuhi filter dan pencarian.")

    a, b = st.columns([1, 1])
    with a, st.container(key="card_scatter"):
        ui.card_title("Support vs Lift", "Setiap titik = satu aturan; arahkan kursor untuk detail")
        if len(view):
            st.plotly_chart(charts.rules_scatter(view), config=PLOT_CONFIG, width="stretch", key="ch_scatter")
        else:
            st.info("Tidak ada aturan untuk diplot.")
        ui.caption("Lift > 1 berarti dua produk muncul bersama lebih sering daripada jika saling bebas. "
                   "Signifikansi diuji dengan chi-square 2×2 dan dikoreksi FDR.")
    with b, st.container(key="card_algo"):
        ui.card_title("Perbandingan Apriori vs FP-Growth", "Hasil penelitian: Colab, 5 ulangan, min support 0,2%")
        nb = pd.DataFrame({"Algoritma": list(NOTEBOOK_TIMING),
                           "Rata-rata (detik)": [v[0] for v in NOTEBOOK_TIMING.values()],
                           "SD (detik)": [v[1] for v in NOTEBOOK_TIMING.values()]})
        st.plotly_chart(charts.timing_bars(nb), config=PLOT_CONFIG, width="stretch", key="ch_timing_nb")
        ui.caption("Notebook: 330 itemset pada kedua algoritma dan himpunan itemset identik. Pada lingkungan Colab "
                   "tersebut Apriori lebih cepat. Waktu bergantung pada versi mlxtend dan perangkat.")
        if st.button("Ukur ulang di server ini (5 ulangan)", key="bench_btn"):
            st.session_state["bench_sup"] = round(min_sup, 4)
        if "bench_sup" in st.session_state:
            bt, same = association.benchmark(df, st.session_state["bench_sup"])
            show = bt.assign(**{"Rata-rata (detik)": bt["Rata-rata (detik)"].map(lambda v: fnum(v, 4)),
                                "SD (detik)": bt["SD (detik)"].map(lambda v: fnum(v, 4))})
            st.dataframe(show, hide_index=True, width="stretch")
            ui.caption(f"Min support {fnum(st.session_state['bench_sup'] * 100, 1)}%. Himpunan itemset kedua "
                       f"algoritma <b>{'identik' if same else 'berbeda'}</b>.")

    with st.container(key="card_heat"):
        ui.card_title("Lift antar 15 Produk Teratas", "Putih = lift 1 (tidak ada hubungan); burgundy = lift > 1; "
                      "abu kecokelatan = lift < 1")
        L, C = association.lift_matrix(df, 15)
        st.plotly_chart(charts.lift_heatmap(L, C), config=PLOT_CONFIG, width="stretch", key="ch_heat")
        ui.caption("Heatmap dihitung dari seluruh transaksi, tidak bergantung pada filter di atas.")

    with st.expander("Catatan metode aturan asosiasi"):
        st.markdown(
            "- Frequent itemset dihitung tanpa batas ukuran (`max_len=None`) seperti notebook. Pada min support "
            "0,2% itemset terbesar berukuran 2, sehingga seluruh aturan berupa pasangan produk dua arah.\n"
            "- Aturan dibentuk dengan `association_rules(metric='lift', min_threshold=1.0)`.\n"
            "- p-value: chi-square 2×2 tanpa koreksi kontinuitas. q-value: Benjamini-Hochberg atas seluruh aturan "
            "lift ≥ 1 (kedua arah), sama dengan notebook.\n"
            "- Filter minimum lift dan \"hanya signifikan\" menyaring tampilan. q-value tetap dihitung atas keluarga "
            "aturan lift ≥ 1 agar konsisten dengan prosedur penelitian.")
