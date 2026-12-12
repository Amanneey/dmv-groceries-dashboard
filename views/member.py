"""Halaman Member Explorer & Product Recommendation."""
import pandas as pd
import streamlit as st

from src import ui
from src.config import SEG_COLORS, fdate, fnum
from src.data import member_history


def render(ctx):
    df, feat, seg, rules = ctx["df"], ctx["feat"], ctx["seg_default"], ctx["rules_def"]
    left, right = st.columns([1.05, 1])

    with left, st.container(key="card_member"):
        ui.card_title("Member Explorer", "Label klaster dari model penelitian (K-Means, K = 3, fitur R/F/UI)")
        ids = feat.index.tolist()
        mem = st.selectbox("Cari nomor anggota", ids, index=0, key="mem_id",
                           placeholder="Ketik nomor anggota", help="Ketik untuk mencari di antara "
                           f"{fnum(len(ids))} anggota")
        f = feat.loc[mem]
        s = seg[mem]
        st.markdown(f"""<div style="display:flex;align-items:center;gap:10px;margin:2px 0 4px 0">
            <span style="font-family:'Libre Baskerville',Georgia,serif;font-size:20px;color:#501526;font-weight:700">
            Anggota {mem}</span><span class="badge"><span style="width:8px;height:8px;border-radius:50%;
            background:{SEG_COLORS.get(s, '#501526')};display:inline-block"></span>{s}</span></div>""",
                    unsafe_allow_html=True)
        ui.mini_kpis([
            ("clock", "Recency", f"{fnum(f['recency'])} hari"),
            ("receipt", "Frequency", fnum(f["frequency"])),
            ("package", "Total Items", fnum(f["total_items"])),
            ("layers", "Unique Items", fnum(f["unique_items"])),
        ])
        ui.caption("Recency dihitung terhadap 31-12-2015 (tanggal acuan notebook). Frequency = jumlah tanggal "
                   "transaksi. Total items dihitung setelah penghapusan duplikat (anggota, tanggal, produk).")
        hist = member_history(df, mem)
        st.markdown('<div style="height:6px"></div>', unsafe_allow_html=True)
        ui.card_title("Riwayat Pembelian", f"{len(hist)} transaksi tercatat")
        st.dataframe(pd.DataFrame({"Tanggal": hist["Date"].map(fdate), "Jumlah produk": hist["n"],
                                   "Produk yang dibeli": hist["itemDescription"]}),
                     hide_index=True, width="stretch", height=min(38 + 35 * len(hist), 320))

    with right, st.container(key="card_reco"):
        ui.card_title("Rekomendasi Produk", "Jika membeli X, kemungkinan membeli Y · aturan aktual min support 0,2%, "
                      "lift ≥ 1")
        with_rules = sorted(rules["Jika membeli"].unique()) if len(rules) else []
        all_items = sorted(df["itemDescription"].unique())
        prod = st.selectbox("Jika membeli", all_items, index=None, key="reco_item", placeholder="Pilih produk")
        if prod is None:
            ui.note(f"Pilih produk untuk melihat aturan. Hanya {len(with_rules)} dari {len(all_items)} produk yang "
                    "memiliki aturan dengan lift ≥ 1 pada min support 0,2%.", "info", soft=True)
        else:
            r = rules[rules["Jika membeli"] == prod]
            if r.empty:
                ui.note(f"Tidak ada aturan dengan lift ≥ 1 untuk <b>{prod}</b> pada min support 0,2%. Data tidak "
                        "mendukung rekomendasi produk pendamping untuk produk ini.", "info")
            else:
                st.dataframe(pd.DataFrame({
                    "Produk rekomendasi": r["Maka membeli"],
                    "Confidence (%)": (r["confidence"] * 100).map(lambda v: fnum(v, 2)),
                    "Lift": r["lift"].map(lambda v: fnum(v, 3)), "q-value BH": r["q_BH"].map(lambda v: fnum(v, 4)),
                    "Status": r["signifikan"].map({True: "Signifikan", False: "Tidak signifikan"})}),
                    hide_index=True, width="stretch")
                if not r["signifikan"].any():
                    ui.note("Tidak ada aturan yang signifikan setelah koreksi FDR. Hubungan di atas bersifat "
                            "indikatif dan tidak boleh dipakai sebagai dasar keputusan bundling.", "triangle-alert")
        st.markdown('<div class="cap" style="margin-top:6px"><b>Produk yang memiliki aturan:</b> '
                    + ", ".join(with_rules) + "</div>", unsafe_allow_html=True)
