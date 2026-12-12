"""Halaman Customer Segmentation: kontrol klaster, metrik evaluasi, PCA, profil, pemilihan K, K-Means vs Ward."""
import pandas as pd
import streamlit as st

from src import charts, clustering, ui
from src.charts import PLOT_CONFIG
from src.config import (FEATURE_LABEL, FEATURES, FEATURES_DEFAULT, K_DEFAULT, SEG_COLORS, fnum)

ACTIONS = {
    "Aktif": "Pertahankan melalui program loyalitas dan penawaran produk pelengkap.",
    "Reguler": "Dorong frekuensi kunjungan, misalnya kupon untuk kunjungan berikutnya.",
    "Tidak aktif": "Aktifkan kembali dengan promo comeback berbatas waktu atau pengingat personal.",
}
WORDS = {"recency": ("transaksi terakhir paling baru", "transaksi terakhir di tengah", "paling lama tidak bertransaksi"),
         "frequency": ("frekuensi belanja tertinggi", "frekuensi menengah", "frekuensi terendah"),
         "unique_items": ("variasi produk terluas", "variasi produk menengah", "variasi produk tersempit")}


def describe(prof, cid):
    """Deskripsi segmen disusun dari peringkat rata-rata fitur pada profil aktual."""
    parts = []
    for f, (lo_word, mid_word, hi_word) in WORDS.items():
        rank = prof[f].rank(ascending=(f == "recency"))[cid]   # 1 = paling 'baik'
        parts.append(lo_word if rank == 1 else hi_word if rank == len(prof) else mid_word)
    return parts[0].capitalize() + ", " + ", ".join(parts[1:]) + "."


def render(ctx):
    feat = ctx["feat"]
    with st.container(key="card_seg_ctl"):
        ui.card_title("Konfigurasi Klaster", "Default penelitian: K-Means, K = 3, fitur recency, frequency, "
                      "unique items")
        c1, c2, c3 = st.columns([2.4, 1.6, 1.1], vertical_alignment="bottom")
        cols = c1.multiselect("Fitur (minimal 2)", FEATURES, FEATURES_DEFAULT, key="seg_cols",
                              format_func=lambda c: FEATURE_LABEL[c])
        k = c2.slider("Jumlah klaster (K)", 2, 8, K_DEFAULT, key="seg_k")
        method = c3.segmented_control("Metode", ["K-Means", "Ward"], default="K-Means", key="seg_method") \
            or "K-Means"
    if len(cols) < 2:
        ui.note("Pilih minimal dua fitur untuk menjalankan klasterisasi.", "info")
        return
    cols = tuple(c for c in FEATURES if c in cols)   # urutan tetap agar cache konsisten
    res = clustering.run_cluster(feat, cols, k, method)
    ari, ct = clustering.compare_methods(feat, cols, k)
    m = res["metrics"]
    ui.kpi_row([
        ("chart-scatter", "Silhouette Score", fnum(m["silhouette"], 3), "rentang −1 s.d. 1, makin tinggi makin baik"),
        ("grid-3x3", "Davies-Bouldin Index", fnum(m["db"], 3), "makin rendah makin baik"),
        ("chart-column", "Calinski-Harabasz Index", fnum(m["ch"], 1), "makin tinggi makin baik"),
        ("git-compare", "Adjusted Rand Index", fnum(ari, 3), f"K-Means vs Ward, K = {k}; 1 = identik, 0 = acak"),
    ])
    if "total_items" in cols and ("frequency" in cols or "unique_items" in cols):
        ui.note("total_items berkorelasi sangat tinggi dengan frequency dan unique_items (VIF 33,15 di notebook). "
                "Penelitian membuang total_items dari konfigurasi akhir.", "triangle-alert", soft=True)

    names = res["names"]
    order = clustering.ordered_names(names)
    seg = clustering.segment_series(feat, res)
    a, b = st.columns([1.15, 1])
    with a, st.container(key="card_pca"):
        ui.card_title("Visualisasi Klaster (PCA 2D)", f"Satu titik = satu anggota · {method}, K = {k}")
        st.plotly_chart(charts.pca_scatter(res["pc"], seg, feat.index.values, order, res["evr"]),
                        config=PLOT_CONFIG, width="stretch", key="ch_pca")
        ui.caption("PCA hanya untuk visualisasi; klasterisasi dilakukan pada fitur terstandardisasi.")
    with b, st.container(key="card_prof"):
        ui.card_title("Profil Klaster", "Rata-rata fitur asli per klaster (fitur yang dipakai model)")
        st.plotly_chart(charts.profile_bars(res["profile"], names, list(cols), order), config=PLOT_CONFIG,
                        width="stretch", key="ch_prof")
        prof = res["profile"].copy()
        prof.index = [names[c] for c in prof.index]
        prof = prof.loc[order]
        tbl = pd.DataFrame({"Anggota": prof["anggota"].map(fnum), "%": prof["persen"].map(lambda v: fnum(v, 1)),
                            **{FEATURE_LABEL[c]: prof[c].map(lambda v: fnum(v, 2)) for c in cols},
                            "Silhouette": prof["silhouette"].map(lambda v: fnum(v, 3))})
        st.dataframe(tbl, width="stretch")
        lab_df = pd.DataFrame({"Member_number": feat.index, "klaster": res["labels"], "segmen": seg.values})
        with st.container(key="dl"):
            st.download_button("Unduh label klaster (CSV)", lab_df.to_csv(index=False).encode("utf-8"),
                               f"label_klaster_{method}_K{k}.csv", "text/csv", key="dl_labels")

    if k == 3 and set(order) == set(SEG_COLORS):
        ui.section("Interpretasi Segmen", "sparkles", "Nama segmen ditetapkan dari profil aktual: recency rata-rata "
                   "terbesar = Tidak aktif; frequency terbesar di antara sisanya = Aktif.")
        cs = st.columns(3)
        inv = {v: kk for kk, v in names.items()}
        for col, nm in zip(cs, order):
            p = res["profile"].loc[inv[nm]]
            desc, act = describe(res["profile"], inv[nm]), ACTIONS[nm]
            col.markdown(f"""<div class="seg-card"><div class="h"><span style="width:10px;height:10px;
                border-radius:50%;background:{SEG_COLORS[nm]};display:inline-block"></span>{nm}</div>
                <div class="n">{fnum(p['anggota'])} anggota · {fnum(p['persen'], 1)}%</div>
                <p>Recency {fnum(p['recency'], 1)} hari · frequency {fnum(p['frequency'], 2)} · unique items
                {fnum(p['unique_items'], 2)}</p><p>{desc}</p><p><b>Rekomendasi:</b> {act}</p></div>""",
                         unsafe_allow_html=True)
        ui.caption("Deskripsi disusun otomatis dari peringkat rata-rata recency, frequency, dan unique items pada "
                   "profil yang sedang tampil; rekomendasi tindakan bersifat saran bisnis.")
    else:
        ui.note(f"Nama segmen Aktif/Reguler/Tidak aktif hanya dipakai untuk K = 3. Untuk K = {k} klaster diberi "
                "nomor; Klaster 1 = rata-rata frequency tertinggi.", "info", soft=True)

    ui.section("Analisis Pemilihan K", "trending-up", "Metrik K = 2 sampai 8 untuk fitur terpilih; pita abu "
               "menandai K yang sedang dipilih.")
    ktab = clustering.k_selection(feat, cols)
    e1, e2, e3 = st.columns(3)
    for col, metric, better, key in ((e1, "Silhouette", "makin tinggi makin baik", "ks"),
                                     (e2, "Davies-Bouldin", "makin rendah makin baik", "kd"),
                                     (e3, "Calinski-Harabasz", "makin tinggi makin baik", "kc")):
        with col, st.container(key=f"card_{key}"):
            ui.card_title(f"{metric} menurut K")
            st.plotly_chart(charts.k_lines(ktab, metric, k, better), config=PLOT_CONFIG, width="stretch",
                            key=f"ch_{key}")
    km = ktab[ktab["Metode"] == "K-Means"].set_index("K")
    ui.caption(f"K-Means: silhouette tertinggi pada K = {km['Silhouette'].idxmax()}, Davies-Bouldin terendah pada "
               f"K = {km['Davies-Bouldin'].idxmin()}, Calinski-Harabasz tertinggi pada K = "
               f"{km['Calinski-Harabasz'].idxmax()}.")

    ui.section("K-Means vs Ward", "git-compare", f"Kesepakatan dua metode pada K = {k} (ARI = {fnum(ari, 3)})")
    w1, w2 = st.columns(2)
    with w1, st.container(key="card_ct"):
        ui.card_title("Tabulasi silang label klaster", "Baris K-Means, kolom Ward (nomor setelah pelabelan ulang)")
        st.plotly_chart(charts.crosstab_heatmap(ct), config=PLOT_CONFIG, width="stretch", key="ch_ct")
    with w2, st.container(key="card_cnt"):
        ui.card_title("Jumlah anggota per klaster")
        st.plotly_chart(charts.count_compare(ct.sum(axis=1), ct.sum(axis=0)), config=PLOT_CONFIG,
                        width="stretch", key="ch_cnt")
    ui.caption("Nomor klaster kedua metode sama-sama diurutkan dari rata-rata frequency tertinggi, sehingga "
               "diagonal tabulasi silang menunjukkan anggota yang dikelompokkan serupa.")
