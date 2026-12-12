"""Segmentasi anggota. Prosedur identik dengan notebook utama 3.4 sampai 5.2:
StandardScaler, K-Means (n_init=20, random_state=42), Ward linkage, PCA 2 dimensi,
pelabelan ulang klaster berdasarkan rata-rata frequency (klaster 1 = paling aktif)."""
import numpy as np
import pandas as pd
import streamlit as st
from sklearn.cluster import AgglomerativeClustering, KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import (adjusted_rand_score, calinski_harabasz_score, davies_bouldin_score,
                             silhouette_samples, silhouette_score)
from sklearn.preprocessing import StandardScaler

from .config import FEATURES, KMEANS_N_INIT, SEED, SEG_ORDER


def standardize(feat, cols):
    return StandardScaler().fit_transform(feat[list(cols)].astype(float))


def fit_labels(Z, k, method):
    if method == "K-Means":
        return KMeans(k, n_init=KMEANS_N_INIT, random_state=SEED).fit_predict(Z)
    return AgglomerativeClustering(k, linkage="ward").fit_predict(Z)


def relabel(lab, ref):
    """Klaster 1 = rata-rata frequency tertinggi (fungsi relabel notebook 4.5)."""
    order = pd.Series(np.asarray(ref)).groupby(lab).mean().sort_values(ascending=False).index
    m = {o: i + 1 for i, o in enumerate(order)}
    return np.array([m[x] for x in lab])


def segment_names(prof, k):
    """Nama Aktif/Reguler/Tidak aktif hanya untuk K = 3 dan ditetapkan dari profil aktual:
    recency rata-rata terbesar = Tidak aktif, frequency terbesar di sisanya = Aktif."""
    if k != 3:
        return {c: f"Klaster {c}" for c in prof.index}
    inactive = prof["recency"].idxmax()
    active = prof.drop(index=inactive)["frequency"].idxmax()
    names = {c: "Reguler" for c in prof.index}
    names[inactive], names[active] = "Tidak aktif", "Aktif"
    return names


@st.cache_data(show_spinner="Mengelompokkan anggota...")
def run_cluster(feat, cols, k, method):
    Z = standardize(feat, cols)
    lab = relabel(fit_labels(Z, k, method), feat["frequency"])
    metrics = {"silhouette": silhouette_score(Z, lab), "db": davies_bouldin_score(Z, lab),
               "ch": calinski_harabasz_score(Z, lab)}
    sil_s = silhouette_samples(Z, lab)
    prof = feat[FEATURES].groupby(lab).mean()
    prof.insert(0, "anggota", pd.Series(lab).value_counts().sort_index().values)
    prof.insert(1, "persen", prof["anggota"] / len(lab) * 100)
    prof["silhouette"] = pd.Series(sil_s).groupby(lab).mean().values
    names = segment_names(prof, k)
    pcs = PCA(2, random_state=SEED).fit(Z)
    return {"labels": lab, "metrics": metrics, "profile": prof, "names": names,
            "pc": pcs.transform(Z), "evr": pcs.explained_variance_ratio_}


@st.cache_data(show_spinner="Menghitung metrik untuk K = 2 sampai 8...")
def k_selection(feat, cols):
    Z = standardize(feat, cols)
    rows = []
    for k in range(2, 9):
        for method in ("K-Means", "Ward"):
            lab = fit_labels(Z, k, method)
            rows.append({"K": k, "Metode": method, "Silhouette": silhouette_score(Z, lab),
                         "Davies-Bouldin": davies_bouldin_score(Z, lab),
                         "Calinski-Harabasz": calinski_harabasz_score(Z, lab)})
    return pd.DataFrame(rows)


@st.cache_data(show_spinner=False)
def compare_methods(feat, cols, k):
    km = run_cluster(feat, cols, k, "K-Means")["labels"]
    wd = run_cluster(feat, cols, k, "Ward")["labels"]
    return adjusted_rand_score(km, wd), pd.crosstab(pd.Series(km, name="K-Means"), pd.Series(wd, name="Ward"))


def segment_series(feat, res):
    return pd.Series(res["labels"], index=feat.index).map(res["names"])


def ordered_names(names):
    vals = list(names.values())
    if set(vals) == set(SEG_ORDER):
        return SEG_ORDER
    return [names[c] for c in sorted(names)]
