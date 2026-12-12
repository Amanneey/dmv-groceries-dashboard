"""Pembuat grafik Plotly dengan gaya seragam (palet burgundy, gridline tipis, tooltip)."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from .config import (BORDER, BULAN, BURGUNDY, FEATURE_LABEL, MUTED, ROSE, ROSE_LIGHT, SEG_COLORS, SYMBOLS,
                     TEXT, WHITE, fnum, fpct)

FONT = "Inter, Lato, Arial, sans-serif"
PLOT_CONFIG = {"displayModeBar": False, "responsive": True}


def base(fig, h=280, legend=False, margin=None):
    fig.update_layout(
        height=h, template="none", separators=",.",
        paper_bgcolor=WHITE, plot_bgcolor=WHITE,
        font=dict(family=FONT, size=11, color=TEXT),
        margin=margin or dict(l=8, r=8, t=8, b=8),
        showlegend=legend,
        legend=dict(orientation="h", yanchor="bottom", y=1.0, xanchor="left", x=0, font=dict(size=11, color=MUTED),
                    bgcolor="rgba(0,0,0,0)"),
        hoverlabel=dict(bgcolor=WHITE, bordercolor=BORDER, font=dict(family=FONT, size=11, color=TEXT)),
    )
    fig.update_xaxes(showgrid=False, linecolor=BORDER, tickfont=dict(color=MUTED, size=10), zeroline=False,
                     ticks="")
    fig.update_yaxes(gridcolor="#F1E7E5", gridwidth=1, linecolor=BORDER, tickfont=dict(color=MUTED, size=10),
                     zeroline=False, ticks="")
    return fig


def seg_palette(names_in_order):
    """Warna klaster dari variasi burgundy -> rose muda (satu hue, terurut)."""
    if names_in_order == list(SEG_COLORS):
        return dict(SEG_COLORS)
    n = len(names_in_order)
    a = np.array([int(BURGUNDY[i:i + 2], 16) for i in (1, 3, 5)])
    b = np.array([int("#DDB8B9"[i:i + 2], 16) for i in (1, 3, 5)])
    cols = [a + (b - a) * (i / max(n - 1, 1)) for i in range(n)]
    return {nm: "#%02x%02x%02x" % tuple(int(round(v)) for v in c) for nm, c in zip(names_in_order, cols)}


# ------------------------------------------------------------------ Overview
def trend_chart(monthly, mode):
    fig = go.Figure()
    idx = monthly.index
    if mode == "Per tahun":
        for year, color in ((2014, ROSE), (2015, BURGUNDY)):
            s = monthly[[p.year == year for p in idx]]
            fig.add_trace(go.Scatter(
                x=[BULAN[p.month - 1] for p in s.index], y=s.values, name=str(year), mode="lines+markers",
                line=dict(color=color, width=2), marker=dict(size=6, color=color, line=dict(color=WHITE, width=1)),
                hovertemplate=f"%{{x}} {year}<br><b>%{{y:,}}</b> transaksi<extra></extra>"))
        legend = True
    else:
        fig.add_trace(go.Scatter(
            x=[f"{BULAN[p.month - 1]} {str(p.year)[2:]}" for p in idx], y=monthly.values, mode="lines+markers",
            line=dict(color=BURGUNDY, width=2), marker=dict(size=5, color=BURGUNDY),
            hovertemplate="%{x}<br><b>%{y:,}</b> transaksi<extra></extra>"))
        legend = False
    base(fig, 262, legend=legend, margin=dict(l=8, r=8, t=24 if legend else 8, b=8))
    fig.update_yaxes(rangemode="tozero", title=dict(text="Transaksi", font=dict(size=10, color=MUTED)))
    fig.update_xaxes(tickangle=0 if mode == "Per tahun" else -45)
    return fig


def basket_donut(groups):
    total = groups.sum()
    colors = {"1 produk": ROSE_LIGHT, "2 produk": BURGUNDY, "≥ 3 produk": ROSE}
    labels = [f"{k}  ·  {fpct(v / total)}" for k, v in groups.items()]
    fig = go.Figure(go.Pie(
        labels=labels, values=groups.values, hole=0.64, sort=False, direction="clockwise",
        marker=dict(colors=[colors[k] for k in groups.index], line=dict(color=WHITE, width=2)),
        textinfo="none", customdata=[fnum(v) for v in groups.values],
        hovertemplate="%{label}<br><b>%{customdata}</b> transaksi<extra></extra>"))
    top = groups.idxmax()
    fig.add_annotation(text=f"<b>{fpct(groups[top] / total)}</b><br><span style='font-size:10px;color:{MUTED}'>"
                            f"transaksi<br>{top}</span>", x=0.5, y=0.5, showarrow=False,
                       font=dict(size=17, color=BURGUNDY, family=FONT))
    base(fig, 262, legend=True, margin=dict(l=4, r=4, t=4, b=4))
    fig.update_layout(legend=dict(orientation="h", yanchor="top", y=-0.02, x=0.5, xanchor="center",
                                  font=dict(size=10, color=TEXT)))
    return fig


def top_products(support, counts, n):
    s = support.head(n).iloc[::-1]
    c = counts.loc[s.index]
    fig = go.Figure(go.Bar(
        x=s.values * 100, y=s.index, orientation="h", marker=dict(color=BURGUNDY, cornerradius=3),
        text=[fpct(v) for v in s.values], textposition="outside", cliponaxis=False,
        textfont=dict(size=10, color=TEXT), customdata=[fnum(v) for v in c.values],
        hovertemplate="%{y}<br><b>%{customdata}</b> transaksi (%{x:.1f}%)<extra></extra>"))
    h = max(210, 22 * n + 20)
    base(fig, h, margin=dict(l=4, r=36, t=4, b=4))
    fig.update_xaxes(visible=False, range=[0, s.max() * 100 * 1.25])
    fig.update_yaxes(showgrid=False, tickfont=dict(size=10, color=TEXT))
    fig.update_layout(bargap=0.35)
    return fig


# ------------------------------------------------------------------ Market basket
def rules_scatter(rules):
    fig = go.Figure()
    for sig, color, name in ((False, ROSE, "Tidak signifikan"), (True, BURGUNDY, "Signifikan (q < 0,05)")):
        d = rules[rules["signifikan"] == sig]
        if d.empty:
            continue
        fig.add_trace(go.Scatter(
            x=d["support"] * 100, y=d["lift"], mode="markers", name=name,
            marker=dict(size=9, color=color, opacity=0.85, line=dict(color=WHITE, width=1)),
            customdata=np.c_[d["Jika membeli"], d["Maka membeli"], d["confidence"] * 100, d["q_BH"], d["n_AB"]],
            hovertemplate="<b>%{customdata[0]} → %{customdata[1]}</b><br>Support %{x:.2f}%"
                          "<br>Confidence %{customdata[2]:.1f}%<br>Lift %{y:.3f}<br>q-value BH %{customdata[3]:.3f}"
                          "<br>%{customdata[4]} transaksi<extra></extra>"))
    fig.add_hline(y=1, line=dict(color=MUTED, dash="dot", width=1),
                  annotation=dict(text="lift = 1 (independen)", font=dict(size=10, color=MUTED)),
                  annotation_position="bottom right")
    base(fig, 330, legend=True, margin=dict(l=8, r=8, t=28, b=8))
    fig.update_xaxes(title=dict(text="Support (%)", font=dict(size=10, color=MUTED)), showgrid=True,
                     gridcolor="#F1E7E5")
    fig.update_yaxes(title=dict(text="Lift", font=dict(size=10, color=MUTED)))
    return fig


def lift_heatmap(L, C):
    z = L.values
    lo, hi = float(np.nanmin(z)), float(np.nanmax(z))
    lo, hi = min(lo, 0.99), max(hi, 1.01)
    mid = (1 - lo) / (hi - lo)              # posisi lift = 1 pada skala warna (putih)
    text = np.vectorize(lambda v: "" if np.isnan(v) else fnum(v, 2))(z)
    fig = go.Figure(go.Heatmap(
        z=z, x=list(L.columns), y=list(L.index), zmin=lo, zmax=hi,
        colorscale=[[0, MUTED], [mid, WHITE], [mid + (1 - mid) * 0.45, ROSE], [1, BURGUNDY]],
        text=text, texttemplate="%{text}", textfont=dict(size=9),
        customdata=C.values, xgap=2, ygap=2,
        colorbar=dict(title=dict(text="Lift", font=dict(size=10)), thickness=10, tickfont=dict(size=9),
                      tickformat=".2f"),
        hovertemplate="%{y} & %{x}<br>Lift <b>%{z:.3f}</b><br>Dibeli bersama: %{customdata} transaksi<extra></extra>"))
    base(fig, 600, margin=dict(l=8, r=8, t=8, b=8))
    fig.update_xaxes(tickangle=-40, tickfont=dict(size=10, color=TEXT), showline=False, automargin=True)
    fig.update_yaxes(autorange="reversed", tickfont=dict(size=10, color=TEXT), showgrid=False, showline=False,
                     automargin=True)
    return fig


def timing_bars(table, title_suffix=""):
    fig = go.Figure(go.Bar(
        x=table["Algoritma"], y=table["Rata-rata (detik)"], marker=dict(color=[ROSE, BURGUNDY], cornerradius=4),
        error_y=dict(type="data", array=table["SD (detik)"], color=MUTED, thickness=1, width=6),
        text=[fnum(v, 3) + " s" for v in table["Rata-rata (detik)"]], textposition="outside", cliponaxis=False,
        hovertemplate="%{x}<br>Rata-rata %{y:.4f} s<extra></extra>"))
    base(fig, 220, margin=dict(l=8, r=8, t=18, b=8))
    fig.update_yaxes(title=dict(text="Detik" + title_suffix, font=dict(size=10, color=MUTED)), rangemode="tozero")
    fig.update_layout(bargap=0.55)
    return fig


# ------------------------------------------------------------------ Segmentasi
def pca_scatter(pc, seg, member_ids, order, evr):
    pal = seg_palette(order)
    fig = go.Figure()
    for i, nm in enumerate(order):
        m = (seg == nm).values
        fig.add_trace(go.Scattergl(
            x=pc[m, 0], y=pc[m, 1], mode="markers", name=nm,
            marker=dict(size=5, color=pal[nm], opacity=0.6, symbol=SYMBOLS[i % len(SYMBOLS)]),
            customdata=member_ids[m],
            hovertemplate=f"Anggota %{{customdata}}<br>{nm}<extra></extra>"))
    base(fig, 360, legend=True, margin=dict(l=8, r=8, t=28, b=8))
    fig.update_xaxes(title=dict(text=f"PC1 ({fnum(evr[0] * 100, 1)}% variansi)", font=dict(size=10, color=MUTED)),
                     showgrid=True, gridcolor="#F1E7E5")
    fig.update_yaxes(title=dict(text=f"PC2 ({fnum(evr[1] * 100, 1)}% variansi)", font=dict(size=10, color=MUTED)))
    return fig


def profile_bars(prof, names, cols, order):
    pal = seg_palette(order)
    fig = make_subplots(rows=1, cols=len(cols), subplot_titles=[FEATURE_LABEL[c] for c in cols],
                        horizontal_spacing=0.08)
    inv = {v: k for k, v in names.items()}
    for j, c in enumerate(cols, start=1):
        vals = [prof.loc[inv[nm], c] for nm in order]
        fig.add_trace(go.Bar(
            x=order, y=vals, marker=dict(color=[pal[nm] for nm in order], cornerradius=3), showlegend=False,
            text=[fnum(v, 1) for v in vals], textposition="outside", cliponaxis=False, textfont=dict(size=9),
            hovertemplate="%{x}<br>Rata-rata %{y:.2f}<extra></extra>"), row=1, col=j)
    base(fig, 300, margin=dict(l=8, r=8, t=30, b=8))
    fig.update_annotations(font=dict(size=11, color=TEXT, family=FONT))
    fig.update_xaxes(tickfont=dict(size=9, color=MUTED), tickangle=-30 if len(order) > 3 else 0)
    fig.update_yaxes(rangemode="tozero", showticklabels=False)
    fig.update_layout(bargap=0.35)
    return fig


def k_lines(ktab, metric, k_sel, better):
    fig = go.Figure()
    for method, color in (("K-Means", BURGUNDY), ("Ward", ROSE)):
        d = ktab[ktab["Metode"] == method]
        fig.add_trace(go.Scatter(x=d["K"], y=d[metric], name=method, mode="lines+markers",
                                 line=dict(color=color, width=2), marker=dict(size=6, color=color),
                                 hovertemplate=f"{method} K=%{{x}}<br>{metric} %{{y:.3f}}<extra></extra>"))
    fig.add_vline(x=k_sel, line=dict(color=BORDER, width=8), layer="below")
    base(fig, 230, legend=True, margin=dict(l=8, r=8, t=26, b=8))
    fig.update_xaxes(dtick=1, title=dict(text=f"K  ·  {better}", font=dict(size=10, color=MUTED)))
    return fig


def crosstab_heatmap(ct):
    fig = go.Figure(go.Heatmap(
        z=ct.values, x=[f"Ward {c}" for c in ct.columns], y=[f"K-Means {r}" for r in ct.index],
        colorscale=[[0, WHITE], [0.5, ROSE], [1, BURGUNDY]], text=ct.values, texttemplate="%{text}",
        textfont=dict(size=11), xgap=2, ygap=2, showscale=False,
        hovertemplate="%{y} & %{x}<br><b>%{z}</b> anggota<extra></extra>"))
    base(fig, 260)
    fig.update_yaxes(autorange="reversed", showgrid=False, tickfont=dict(color=TEXT))
    fig.update_xaxes(tickfont=dict(color=TEXT))
    return fig


def count_compare(km_counts, wd_counts):
    fig = go.Figure()
    for name, s, color in (("K-Means", km_counts, BURGUNDY), ("Ward", wd_counts, ROSE)):
        fig.add_trace(go.Bar(x=[f"Klaster {i}" for i in s.index], y=s.values, name=name,
                             marker=dict(color=color, cornerradius=3),
                             hovertemplate=f"{name} %{{x}}<br><b>%{{y}}</b> anggota<extra></extra>"))
    base(fig, 260, legend=True, margin=dict(l=8, r=8, t=26, b=8))
    fig.update_layout(barmode="group", bargap=0.35, bargroupgap=0.08)
    return fig
