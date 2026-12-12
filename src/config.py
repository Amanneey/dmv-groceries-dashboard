"""Konstanta global: palet, parameter penelitian, dan helper format angka Indonesia."""
from pathlib import Path

# ------------------------------------------------------------------ palet (maks. 3 warna utama)
BURGUNDY = "#501526"
ROSE = "#C98F94"
IVORY = "#F7F2EF"
WHITE = "#FFFFFF"
TEXT = "#292326"
MUTED = "#806D70"
BORDER = "#E9DAD7"
# turunan palet (hanya variasi gelap-terang burgundy/rose, bukan warna baru)
BURGUNDY_SOFT = "#6B2236"   # menu aktif sidebar
ROSE_SOFT = "#F3E5E4"       # banner, badge, latar ikon
ROSE_LIGHT = "#E6CFCB"

# Warna segmen K = 3 diurutkan dari paling aktif ke paling pasif (skala ordinal satu hue)
SEG_ORDER = ["Aktif", "Reguler", "Tidak aktif"]
SEG_COLORS = {"Aktif": BURGUNDY, "Reguler": "#9C5563", "Tidak aktif": "#D9AEB0"}
SYMBOLS = ["circle", "square", "diamond", "triangle-up", "cross", "x", "star", "hexagon"]

# ------------------------------------------------------------------ parameter penelitian (dari notebook utama)
SEED = 42
REF_DATE = "2015-12-31"                 # tanggal acuan recency (notebook sel 1)
MINSUP_DEFAULT = 0.002                  # notebook 4.2
MIN_LIFT_FAMILY = 1.0                   # association_rules(metric="lift", min_threshold=1.0)
ALPHA = 0.05                            # batas q-value BH
KMEANS_N_INIT = 20                      # notebook 4.4 dan 4.5
K_DEFAULT = 3
FEATURES = ["recency", "frequency", "total_items", "unique_items"]
FEATURES_DEFAULT = ["recency", "frequency", "unique_items"]
FEATURE_LABEL = {"recency": "Recency (hari)", "frequency": "Frequency (transaksi)",
                 "total_items": "Total Items", "unique_items": "Unique Items"}

# Nilai yang dilaporkan notebook utama, dipakai untuk tabel audit di halaman Catatan
NOTEBOOK_REF = {
    "Baris mentah": 38765, "Duplikat dihapus": 759, "Baris bersih": 38006,
    "Anggota": 3898, "Transaksi": 14963, "Produk unik": 167, "Rata-rata item/transaksi": 2.54,
    "Transaksi 2 produk (%)": 66.9, "Produk penutup 80% item": 51,
    "Frequent itemsets (0,2%)": 330, "Aturan lift ≥ 1": 36, "Aturan signifikan (q < 0,05)": 0,
    "Lift maksimum": 1.45, "Silhouette K-Means (K=3)": 0.374, "Silhouette Ward (K=3)": 0.308,
    "Davies-Bouldin (K=3)": 0.895, "Calinski-Harabasz (K=3)": 3665.5, "ARI K-Means vs Ward": 0.272,
    "Klaster Aktif (%)": 32.2, "Klaster Reguler (%)": 44.7, "Klaster Tidak aktif (%)": 23.1,
}
# Hasil uji waktu notebook 4.2 (5 ulangan, Colab). Ditampilkan apa adanya sebagai hasil penelitian.
NOTEBOOK_TIMING = {"Apriori": (0.3261, 0.0143), "FP-Growth": (10.3343, 0.4117)}
# Hasil uji stabilitas notebook 5.2
NOTEBOOK_STABILITY = {"seed": (0.962, 0.038), "subsample": (0.979, 0.017)}

DATA_FILE = "Groceries_dataset.csv"
try:
    APP_DIR = Path(__file__).resolve().parent.parent
except NameError:  # pragma: no cover
    APP_DIR = Path.cwd()
DATA_CANDIDATES = [APP_DIR / DATA_FILE, Path.cwd() / DATA_FILE, Path.cwd() / "dashboard" / DATA_FILE]

BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]


# ------------------------------------------------------------------ format angka gaya Indonesia
def fnum(x, d=0):
    """3898 -> '3.898'; 2.54 -> '2,54'."""
    s = f"{x:,.{d}f}"
    return s.replace(",", "_").replace(".", ",").replace("_", ".")


def fpct(x, d=1):
    """0.669 -> '66,9%' (input proporsi)."""
    return fnum(x * 100, d) + "%"


def fdate(ts):
    return f"{ts.day:02d} {BULAN[ts.month - 1]} {ts.year}"
