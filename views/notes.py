"""Halaman Methodology & Notes: metode, keterbatasan, audit angka terhadap notebook utama."""
import pandas as pd
import streamlit as st

from src import ui
from src.config import NOTEBOOK_REF, NOTEBOOK_STABILITY, NOTEBOOK_TIMING, fnum


def audit_table(ctx):
    rows = []
    for name, ref in NOTEBOOK_REF.items():
        val = ctx["audit"].get(name)
        if val is None:
            rows.append((name, ref, "tidak tersedia", "—"))
            continue
        txt = repr(float(ref))
        d = 0 if txt.endswith(".0") else len(txt.split(".")[1])   # desimal sesuai pelaporan notebook
        ok = round(float(val), d) == round(float(ref), d)
        rows.append((name, fnum(ref, d), fnum(val, d), "Sesuai" if ok else "Berbeda"))
    return pd.DataFrame(rows, columns=["Besaran", "Notebook utama", "Dashboard", "Status"])


def render(ctx):
    log = ctx["log"]
    left, right = st.columns([1.25, 1])
    with left:
        ui.section("Metodologi", "flask-conical")
        with st.expander("Preprocessing", expanded=True):
            st.markdown(f"""
- **Missing values:** {fnum(log['missing'])} sel kosong pada data mentah; baris tanpa anggota, tanggal, atau produk
  dibuang.
- **Parsing tanggal:** format `dd-mm-yyyy`, cadangan `dayfirst` untuk format lain. Gagal parse: {fnum(log['bad_date'])}.
  Rentang {log['date_min']:%d-%m-%Y} s.d. {log['date_max']:%d-%m-%Y}.
- **Standardisasi teks:** nama produk di-*strip* dan diubah ke huruf kecil.
- **Penghapusan duplikat:** baris dengan (anggota, tanggal, produk) sama dihapus: {fnum(log['dup'])} baris,
  dari {fnum(log['raw'])} menjadi {fnum(log['clean'])} baris.
- **Transaction ID:** kombinasi (Member_number, Date).
- **Basket matrix:** matriks biner {fnum(ctx['stats']['transactions'])} transaksi × {ctx['stats']['products']} produk.
""")
        with st.expander("Market Basket Analysis"):
            st.markdown("""
- **Apriori** membangkitkan kandidat itemset level demi level dan memangkas kandidat yang tidak frequent.
  **FP-Growth** memadatkan transaksi ke FP-tree lalu menambang pola tanpa membangkitkan kandidat. Keduanya harus
  menghasilkan himpunan itemset yang sama.
- **Support** P(A ∩ B), **confidence** P(B | A), **lift** P(A ∩ B) / (P(A) P(B)). Lift 1 berarti independen.
- **Chi-square 2×2** tanpa koreksi kontinuitas menguji independensi A dan B untuk setiap aturan.
- **FDR Benjamini-Hochberg** mengoreksi p-value atas seluruh aturan lift ≥ 1; aturan signifikan bila q < 0,05.
- Min support 0,2% (setara 30 transaksi) dipilih dari uji sensitivitas 1%, 0,5%, 0,3%, 0,2%, dan 0,1%.
""")
        with st.expander("Customer Segmentation"):
            st.markdown("""
- **Feature engineering:** recency (hari sejak transaksi terakhir hingga 31-12-2015), frequency (jumlah transaksi),
  total_items, unique_items.
- **Seleksi fitur:** total_items dibuang karena VIF 33,15 dan korelasi sangat tinggi dengan frequency.
  Fitur akhir: recency, frequency, unique_items.
- **StandardScaler** menyamakan skala fitur sebelum klasterisasi.
- **K-Means** (`n_init=20`, `random_state=42`) dan **Ward linkage** sebagai pembanding.
- **PCA** 2 komponen hanya untuk visualisasi.
- **Silhouette** mengukur kerapatan dan keterpisahan (−1 s.d. 1, tinggi lebih baik). **Davies-Bouldin** mengukur
  rasio sebaran terhadap jarak antarpusat (rendah lebih baik). **Calinski-Harabasz** rasio variansi antar dan
  dalam klaster (tinggi lebih baik). **ARI** mengukur kesepakatan dua pelabelan (1 identik, 0 setara acak).
- Klaster diberi nomor ulang: Klaster 1 = rata-rata frequency tertinggi.
""")
        with st.expander("Stabilitas klaster dan uji waktu (hasil notebook)"):
            st.markdown(f"""
- ARI antar 20 seed: {fnum(NOTEBOOK_STABILITY['seed'][0], 3)} ± {fnum(NOTEBOOK_STABILITY['seed'][1], 3)};
  ARI subsampel 80% (30 ulangan): {fnum(NOTEBOOK_STABILITY['subsample'][0], 3)} ±
  {fnum(NOTEBOOK_STABILITY['subsample'][1], 3)}. Klaster K-Means stabil.
- Waktu (5 ulangan, Colab): Apriori {fnum(NOTEBOOK_TIMING['Apriori'][0], 4)} ± {fnum(NOTEBOOK_TIMING['Apriori'][1], 4)} s;
  FP-Growth {fnum(NOTEBOOK_TIMING['FP-Growth'][0], 4)} ± {fnum(NOTEBOOK_TIMING['FP-Growth'][1], 4)} s.
  Urutan kecepatan dapat berbeda di versi mlxtend lain; tombol ukur ulang tersedia di halaman Market Basket.
""")
    with right:
        ui.section("Keterbatasan", "triangle-alert")
        km = ctx["k_table"]
        st.markdown(f"""<div class="seg-card">
<p><b>1. Asosiasi lemah.</b> {len(ctx['rules_def'])} aturan lift ≥ 1, lift maksimum
{fnum(ctx['rules_def']['lift'].max(), 2)}, dan tidak ada yang signifikan setelah koreksi FDR.</p>
<p><b>2. Pemilihan K = 3.</b> Silhouette tertinggi ada pada K = {km['Silhouette'].idxmax()}
({fnum(km['Silhouette'].max(), 3)}), bukan K = 3 ({fnum(km.loc[3, 'Silhouette'], 3)}). K = 3 dipilih karena
Calinski-Harabasz tertinggi, Davies-Bouldin terendah, dan segmen lebih berguna secara bisnis.</p>
<p><b>3. K-Means dan Ward kurang sepakat.</b> ARI {fnum(ctx['audit']['ARI K-Means vs Ward'], 3)}; struktur klaster
tidak sepenuhnya robust terhadap pilihan metode.</p>
<p><b>4. Penghapusan duplikat.</b> {fnum(log['dup'])} baris (anggota, tanggal, produk) dihapus. Pembelian produk
sama lebih dari sekali pada hari yang sama ikut hilang sehingga total_items dapat lebih rendah.</p>
<p><b>5. Definisi recency.</b> Diukur terhadap 31-12-2015, sehari setelah transaksi terakhir pada data
(30-12-2015), bukan terhadap tanggal saat ini.</p>
<p><b>6. Transaksi = (anggota, tanggal).</b> Dua kunjungan anggota yang sama pada satu hari dianggap satu transaksi.
</p></div>""", unsafe_allow_html=True)

    ui.section("Audit Angka terhadap Notebook Utama", "list-ordered",
               "Nilai dashboard dihitung ulang dari CSV saat aplikasi berjalan, lalu dicocokkan dengan output notebook")
    with st.container(key="card_audit"):
        t = audit_table(ctx)
        n_ok = (t["Status"] == "Sesuai").sum()
        ui.card_title("Hasil pencocokan", right=f"{n_ok} dari {len(t)} sesuai")
        st.dataframe(t, hide_index=True, width="stretch", height=38 + 35 * len(t))

    with st.expander("Perbedaan prosedur dengan dashboard sebelumnya (sudah diselaraskan ke notebook)"):
        st.markdown("""
| Aspek | Dashboard sebelumnya | Dashboard ini (mengikuti notebook) |
|---|---|---|
| Tanggal acuan recency | tanggal transaksi terakhir (30-12-2015) | 31-12-2015 |
| K-Means `n_init` | 10 | 20 |
| Keluarga koreksi BH | pasangan unik lift > 1 | seluruh aturan lift ≥ 1 (kedua arah) |
| Batas ukuran itemset | `max_len=3` | tanpa batas (`max_len=None`) |
| Teks produk | strip | strip dan huruf kecil |
| Pelabelan klaster | nama dari profil, nomor bawaan model | nomor ulang menurut frequency, nama dari profil |

Pada data ini perbedaan tersebut tidak mengubah jumlah itemset (330), jumlah aturan (36), maupun jumlah aturan
signifikan (0), tetapi q-value dan rata-rata recency kini identik dengan notebook.
""")
