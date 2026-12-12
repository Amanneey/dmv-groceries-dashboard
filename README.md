# Groceries Analytics: Dashboard FP Data Mining dan Visualisasi

Dashboard Streamlit untuk Market Basket Analysis (Apriori vs FP-Growth) dan segmentasi anggota (K-Means vs Ward)
pada dataset Groceries. Seluruh angka dihitung ulang dari `Groceries_dataset.csv` dengan prosedur yang identik
dengan notebook analisis utama (`Copy_of_Groceries_DataMining_Colab.ipynb`).

## Menjalankan

```bash
pip install -r requirements.txt
streamlit run app.py          # jalankan dari folder ini; Groceries_dataset.csv di folder yang sama
```

## Struktur

```text
app.py                 # entry point: sidebar, header, KPI, panel insight, navigasi, routing halaman
src/config.py          # palet, parameter penelitian, nilai acuan notebook, format angka Indonesia
src/data.py            # pemuatan, preprocessing, basket matrix, fitur anggota
src/association.py     # Apriori/FP-Growth, association rules, chi-square, FDR BH, heatmap lift
src/clustering.py      # StandardScaler, K-Means, Ward, PCA, metrik, pemilihan K
src/charts.py          # grafik Plotly bergaya seragam
src/ui.py              # CSS dan komponen antarmuka
src/icons.py           # ikon Lucide (ISC) yang di-embed
views/                 # overview, mba, segmentation, member, notes
static/fonts/          # Inter dan Libre Baskerville (SIL OFL), disajikan lewat static serving
.streamlit/config.toml # tema burgundy dan enableStaticServing
```

## Deploy di Streamlit Community Cloud

Push seluruh isi folder ini (termasuk `Groceries_dataset.csv`, `static/`, dan `.streamlit/`) ke repositori GitHub
publik, lalu di share.streamlit.io pilih repositori tersebut dengan Main file path `app.py`.
