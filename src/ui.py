"""Komponen antarmuka: CSS, sidebar, header, KPI, panel insight, navigasi horizontal, banner."""
from urllib.parse import quote

import streamlit as st

from .config import (BORDER, BURGUNDY, BURGUNDY_SOFT, IVORY, MUTED, ROSE, ROSE_LIGHT, ROSE_SOFT, SEG_COLORS,
                     SEG_ORDER, TEXT, WHITE, fnum)
from .icons import ICONS

# (kunci, label sidebar, label tab, ikon Lucide)
PAGES = [
    ("overview", "Overview", "Ringkasan", "layout-dashboard"),
    ("mba", "Market Basket Analysis", "Market Basket Analysis", "shopping-cart"),
    ("seg", "Customer Segmentation", "Customer Segmentation", "users"),
    ("member", "Member Explorer & Recommendation", "Member Explorer", "user-search"),
    ("notes", "Methodology & Notes", "Catatan", "book-open"),
]


def icon(name, size=16, color="currentColor", stroke=2):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" '
            f'fill="none" stroke="{color}" stroke-width="{stroke}" stroke-linecap="round" '
            f'stroke-linejoin="round" style="flex-shrink:0">{ICONS[name]}</svg>')


def _mask(name):
    svg = (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' "
           f"stroke-width='2' stroke-linecap='round' stroke-linejoin='round'>{ICONS[name]}</svg>")
    return f'url("data:image/svg+xml;utf8,{quote(svg)}")'


def _icon_rule(selector, name, size=15, after=False):
    pseudo = "::after" if after else "::before"
    return (f'{selector} button{pseudo}{{content:"";display:inline-block;width:{size}px;height:{size}px;'
            f'flex-shrink:0;background-color:currentColor;-webkit-mask:{_mask(name)} no-repeat center/contain;'
            f'mask:{_mask(name)} no-repeat center/contain;margin-{"left" if after else "right"}:8px;}}')


def inject_css():
    icon_css = "\n".join(_icon_rule(f".st-key-side_{k}", ic) + _icon_rule(f".st-key-tab_{k}", ic, 14)
                         for k, _, _, ic in PAGES)
    icon_css += _icon_rule(".st-key-banner_btn", "arrow-right", 14, after=True)
    icon_css += _icon_rule(".st-key-dl", "download", 14)
    st.markdown(f"""
<style>
@font-face {{font-family:'Inter'; font-style:normal; font-weight:400; font-display:swap; src:url('app/static/fonts/inter-latin-400-normal.woff2') format('woff2');}}
@font-face {{font-family:'Inter'; font-style:normal; font-weight:500; font-display:swap; src:url('app/static/fonts/inter-latin-500-normal.woff2') format('woff2');}}
@font-face {{font-family:'Inter'; font-style:normal; font-weight:600; font-display:swap; src:url('app/static/fonts/inter-latin-600-normal.woff2') format('woff2');}}
@font-face {{font-family:'Inter'; font-style:normal; font-weight:700; font-display:swap; src:url('app/static/fonts/inter-latin-700-normal.woff2') format('woff2');}}
@font-face {{font-family:'Libre Baskerville'; font-style:normal; font-weight:400; font-display:swap; src:url('app/static/fonts/libre-baskerville-latin-400-normal.woff2') format('woff2');}}
@font-face {{font-family:'Libre Baskerville'; font-style:normal; font-weight:700; font-display:swap; src:url('app/static/fonts/libre-baskerville-latin-700-normal.woff2') format('woff2');}}
html, body, [class*="css"], .stApp, button, input, textarea, select {{font-family: 'Inter', 'Lato', Arial, sans-serif;}}
.stApp {{background:{IVORY}; color:{TEXT};}}
header[data-testid="stHeader"] {{display:none;}}
[data-testid="stToolbar"], [data-testid="stDecoration"], #MainMenu, footer {{display:none !important;}}
.block-container {{padding:1.1rem 1.5rem 2rem 1.5rem !important; max-width:100% !important;}}
[data-testid="stVerticalBlock"] {{gap:0.75rem;}}
[data-testid="stHorizontalBlock"] {{gap:0.85rem;}}
p, li, label {{font-size:13px;}}
h1, h2, h3, h4 {{font-family:'Libre Baskerville', Georgia, serif; color:{BURGUNDY};}}

/* ---------- sidebar ---------- */
section[data-testid="stSidebar"] {{background:{BURGUNDY}; width:212px !important; min-width:212px !important;}}
section[data-testid="stSidebar"] > div {{background:{BURGUNDY};}}
[data-testid="stSidebarHeader"] {{display:none;}}
[data-testid="stSidebarCollapseButton"], [data-testid="stSidebarCollapsedControl"],
[data-testid="collapsedControl"] {{display:none !important;}}
[data-testid="stSidebarResizeHandle"] {{display:none;}}
[data-testid="stSidebarUserContent"] {{padding:1.2rem 0.85rem 1rem 0.85rem;}}
section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {{gap:0.3rem;}}
.brand {{display:flex; flex-direction:column; gap:6px; color:{IVORY}; padding:2px 4px 18px 4px;
  border-bottom:1px solid rgba(247,242,239,.14); margin-bottom:12px;}}
.brand .name {{font-family:'Libre Baskerville', Georgia, serif; font-weight:700; font-size:17px; line-height:1.25;}}
.brand .sub {{font-size:10.5px; color:rgba(247,242,239,.7); letter-spacing:.02em;}}
section[data-testid="stSidebar"] .stButton button {{width:100%; justify-content:flex-start; text-align:left;
  border:none; border-radius:9px; padding:9px 10px; min-height:0; background:transparent;
  color:rgba(247,242,239,.86); transition:background .15s ease;}}
section[data-testid="stSidebar"] .stButton button p {{font-size:11.5px; font-weight:500; line-height:1.35;
  text-align:left; word-break:normal; overflow-wrap:normal; hyphens:none;}}
section[data-testid="stSidebar"] .stButton button > div {{flex:1 1 auto; justify-content:flex-start; width:auto !important;}}
section[data-testid="stSidebar"] .stButton button span {{text-align:left;}}
.st-key-hnav .stButton button > div, .st-key-banner_btn button > div {{flex:0 0 auto !important; width:auto !important;}}
section[data-testid="stSidebar"] .stButton button:hover {{background:rgba(255,255,255,.07); color:{WHITE};}}
section[data-testid="stSidebar"] .stButton button[kind="primary"] {{background:{BURGUNDY_SOFT}; color:{WHITE};
  box-shadow:inset 3px 0 0 {ROSE};}}
section[data-testid="stSidebar"] .stButton button:focus:not(:active) {{color:{WHITE}; border:none;}}
.side-foot {{position:fixed; bottom:18px; left:18px; width:176px; color:rgba(247,242,239,.62);
  font-size:10.5px; line-height:1.5; font-style:italic; border-top:1px solid rgba(247,242,239,.14); padding-top:10px;}}

/* ---------- header ---------- */
.gh {{display:flex; justify-content:space-between; align-items:center; gap:16px; padding:0 0 12px 0;
  border-bottom:1px solid {BORDER}; margin-bottom:2px; min-height:62px;}}
.gh h1 {{font-size:27px; margin:0; line-height:1.15; font-weight:700; padding:0;}}
.gh .sub {{color:{MUTED}; font-size:13px; margin-top:4px;}}
.chips {{display:flex; gap:8px; flex-wrap:wrap; justify-content:flex-end;}}
.chip {{display:flex; align-items:center; gap:6px; background:{WHITE}; border:1px solid {BORDER};
  border-radius:999px; padding:5px 11px; font-size:11px; color:{MUTED}; white-space:nowrap;}}
.chip b {{color:{TEXT}; font-weight:600;}}
.dot {{width:7px; height:7px; border-radius:50%; background:{BURGUNDY}; box-shadow:0 0 0 3px {ROSE_SOFT};}}

/* ---------- kartu ---------- */
div[class*="st-key-card"] {{background:{WHITE}; border:1px solid {BORDER}; border-radius:12px;
  padding:14px 16px 12px 16px; box-shadow:0 1px 2px rgba(80,21,38,.03);}}
div[class*="st-key-card"] [data-testid="stVerticalBlock"] {{gap:0.55rem;}}
.ct {{display:flex; justify-content:space-between; align-items:flex-start; gap:8px;}}
.ct .t {{font-size:13.5px; font-weight:600; color:{TEXT}; line-height:1.3;}}
.ct .s {{font-size:11px; color:{MUTED}; margin-top:2px; line-height:1.4;}}
.ct .r {{font-size:11px; color:{BURGUNDY}; font-weight:600; white-space:nowrap;}}
.sec {{font-family:'Libre Baskerville', Georgia, serif; font-size:18px; color:{BURGUNDY}; font-weight:700;
  margin:6px 0 0 0; display:flex; align-items:center; gap:8px;}}
.sec-sub {{color:{MUTED}; font-size:12px; margin-top:-4px;}}

.kpis {{display:grid; grid-template-columns:repeat(4, minmax(0,1fr)); gap:14px; margin-bottom:12px;}}
.kpi {{background:{WHITE}; border:1px solid {BORDER}; border-radius:12px; padding:13px 16px; display:flex;
  align-items:center; gap:14px; min-height:78px;}}
.kpi .ic {{width:42px; height:42px; border-radius:50%; background:{BURGUNDY}; display:flex; align-items:center;
  justify-content:center; flex-shrink:0;}}
.kpi .lab {{font-size:12px; color:{MUTED}; line-height:1.3;}}
.kpi .val {{font-size:27px; font-weight:600; color:{BURGUNDY}; line-height:1.15; font-variant-numeric:tabular-nums;
  letter-spacing:-0.01em;}}
.kpi .kn {{font-size:10.5px; color:{MUTED}; margin-top:1px;}}
.mini {{display:grid; gap:12px;}}
.mini .kpi {{min-height:66px; padding:11px 14px;}}
.mini .kpi .ic {{width:34px; height:34px; background:{ROSE_SOFT};}}
.mini .kpi .val {{font-size:21px; white-space:nowrap;}}
.mini .kpi .lab {{white-space:nowrap;}}

.panel-h {{display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;}}
.panel-h .t {{font-family:'Libre Baskerville', Georgia, serif; font-size:17px; font-weight:700; color:{BURGUNDY};
  display:flex; align-items:center; gap:8px;}}
.panel-h .t:before {{content:""; width:3px; height:17px; background:{BURGUNDY}; border-radius:2px;}}
.badge {{display:inline-flex; align-items:center; gap:5px; background:{ROSE_SOFT}; color:{BURGUNDY};
  border:1px solid {ROSE_LIGHT}; border-radius:999px; padding:3px 10px; font-size:11px; font-weight:600;}}
.hero {{font-family:'Libre Baskerville', Georgia, serif; color:{BURGUNDY}; font-weight:700; font-size:34px;
  line-height:1.1;}}
.hero small {{font-size:22px; color:{MUTED}; font-weight:400;}}
.hero-l {{font-size:12px; color:{TEXT}; margin-top:4px;}}
.meta {{font-size:11px; color:{MUTED}; line-height:1.55; margin-top:8px; border-top:1px dashed {BORDER};
  padding-top:8px;}}
.stack {{display:flex; height:22px; border-radius:6px; overflow:hidden; gap:2px; background:{WHITE};}}
.stack div {{height:100%;}}
.leg {{display:flex; gap:14px; flex-wrap:wrap; margin-top:9px;}}
.leg span {{display:flex; align-items:center; gap:6px; font-size:11.5px; color:{TEXT};}}
.leg i {{width:9px; height:9px; border-radius:50%; display:inline-block;}}
.leg b {{font-weight:600;}}

/* ---------- navigasi horizontal ---------- */
.st-key-hnav {{background:transparent; padding:2px 0;}}
.st-key-hnav [data-testid="stHorizontalBlock"] {{gap:8px;}}
.st-key-hnav .stButton button {{width:100%; border-radius:9px; padding:7px 10px; min-height:0;
  border:1px solid {BORDER}; background:{WHITE}; color:{TEXT};}}
.st-key-hnav .stButton button p {{font-size:12px; font-weight:500; white-space:nowrap;}}
.st-key-hnav .stButton button:hover {{border-color:{ROSE}; color:{BURGUNDY}; background:{ROSE_SOFT};}}
.st-key-hnav .stButton button[kind="primary"] {{background:{BURGUNDY}; color:{WHITE}; border-color:{BURGUNDY};}}

/* ---------- banner ---------- */
.st-key-banner {{background:{ROSE_SOFT}; border:1px solid {ROSE_LIGHT}; border-radius:12px; padding:14px 18px;}}
.bn {{display:flex; gap:14px; align-items:flex-start;}}
.bn .ic {{width:40px; height:40px; border-radius:50%; background:{WHITE}; display:flex; align-items:center;
  justify-content:center; flex-shrink:0; border:1px solid {ROSE_LIGHT};}}
.bn .t {{font-family:'Libre Baskerville', Georgia, serif; font-size:16px; font-weight:700; color:{BURGUNDY};}}
.bn p {{font-size:12.5px; color:{TEXT}; margin:3px 0 0 0; line-height:1.55;}}
.st-key-banner_btn button {{background:{BURGUNDY}; color:{WHITE}; border:none; border-radius:9px; padding:8px 14px;
  white-space:nowrap;}}
.st-key-banner_btn button p {{font-size:12px; font-weight:600;}}
.st-key-banner_btn button:hover {{background:{BURGUNDY_SOFT}; color:{WHITE};}}

/* ---------- widget & notifikasi ---------- */
[data-testid="stWidgetLabel"] p {{font-size:12px; color:{MUTED}; font-weight:500;}}
.stTextInput input, .stNumberInput input, [data-baseweb="select"] div {{font-size:13px;}}
[data-testid="stSegmentedControl"] button p, [data-testid="stButtonGroup"] button p {{font-size:12px;}}
.st-key-card_top [data-testid="stSlider"] {{margin-top:4px;}}
.st-key-card_p_mba, .st-key-card_p_seg {{min-height:178px;}}
.stButton button[kind="primary"] {{background:{BURGUNDY}; border-color:{BURGUNDY};}}
.stDownloadButton button {{border:1px solid {BORDER}; background:{WHITE}; color:{BURGUNDY}; border-radius:9px;
  padding:6px 12px; min-height:0;}}
.stDownloadButton button p {{font-size:12px; font-weight:600;}}
.note {{background:{ROSE_SOFT}; border-left:3px solid {BURGUNDY}; border-radius:8px; padding:10px 14px;
  font-size:12.5px; color:{TEXT}; line-height:1.55; display:flex; gap:10px; align-items:flex-start;}}
.note.soft {{background:{IVORY}; border-left-color:{ROSE};}}
.cap {{font-size:10.5px; color:{MUTED}; line-height:1.45;}}
.seg-card {{border:1px solid {BORDER}; border-radius:10px; padding:12px 14px; height:100%; background:{WHITE};}}
.seg-card .h {{display:flex; align-items:center; gap:8px; font-weight:600; font-size:14px; color:{TEXT};}}
.seg-card .n {{font-size:11px; color:{MUTED}; margin:2px 0 8px 0;}}
.seg-card p {{font-size:12px; margin:4px 0; line-height:1.5;}}
[data-testid="stExpander"] details {{background:{WHITE}; border:1px solid {BORDER}; border-radius:10px;}}
[data-testid="stExpander"] summary p {{font-size:13px; font-weight:600; color:{BURGUNDY};}}
.stDataFrame {{border:1px solid {BORDER}; border-radius:8px;}}
[data-testid="stMarkdownContainer"] li, [data-testid="stExpander"] p {{font-size:13px; line-height:1.6;}}
[data-testid="stMarkdownContainer"] code {{color:{BURGUNDY}; background:{IVORY}; font-size:12px; padding:1px 5px;
  border-radius:4px;}}
[data-testid="stMarkdownContainer"] table {{font-size:12.5px;}}
[data-testid="stMarkdownContainer"] th {{background:{ROSE_SOFT}; color:{BURGUNDY};}}
{icon_css}
</style>""", unsafe_allow_html=True)


# ------------------------------------------------------------------ navigasi
def current_page():
    if "page" not in st.session_state:
        st.session_state["page"] = "overview"
    return st.session_state["page"]


def go_to(page):
    st.session_state["page"] = page


def sidebar():
    page = current_page()
    with st.sidebar:
        st.markdown(f"""<div class="brand">{icon("shopping-basket", 30, ROSE_SOFT, 1.6)}
            <div class="name">Groceries<br>Analytics</div><div class="sub">Data Mining Dashboard</div></div>""",
                    unsafe_allow_html=True)
        for key, label, _, _ in PAGES:
            st.button(label, key=f"side_{key}", type="primary" if page == key else "secondary",
                      on_click=go_to, args=(key,), width="stretch")
        st.markdown('<div class="side-foot">Explore insights from your groceries dataset.</div>',
                    unsafe_allow_html=True)


def hnav():
    page = current_page()
    with st.container(key="hnav"):
        cols = st.columns([1, 1.45, 1.45, 1.2, 0.9])
        for col, (key, _, label, _) in zip(cols, PAGES):
            col.button(label, key=f"tab_{key}", type="primary" if page == key else "secondary",
                       on_click=go_to, args=(key,), width="stretch")


# ------------------------------------------------------------------ blok konten
def header(log):
    period = f"{log['date_min']:%d/%m/%Y} – {log['date_max']:%d/%m/%Y}"
    st.markdown(f"""<div class="gh"><div><h1>Groceries Analytics</h1>
        <div class="sub">Dashboard Analisis Data Transaksi</div></div>
        <div class="chips"><span class="chip"><span class="dot"></span><b>Dataset dimuat</b>
        {fnum(log['clean'])} baris bersih</span>
        <span class="chip">{icon("calendar", 13, MUTED)} Periode data <b>{period}</b></span></div></div>""",
                unsafe_allow_html=True)


def kpi_html(ic, label, value, note=""):
    n = f'<div class="kn">{note}</div>' if note else ""
    return (f'<div class="kpi"><div class="ic">{icon(ic, 19, WHITE)}</div><div><div class="lab">{label}</div>'
            f'<div class="val">{value}</div>{n}</div></div>')


def kpi_row(items, mini=False, cols=4):
    html = "".join(kpi_html(*it) for it in items)
    cls = "kpis mini" if mini else "kpis"
    st.markdown(f'<div class="{cls}" style="grid-template-columns:repeat({cols}, minmax(0,1fr))">{html}</div>',
                unsafe_allow_html=True)


def mini_kpi_html(ic, label, value, note=""):
    n = f'<div class="kn">{note}</div>' if note else ""
    return (f'<div class="kpi"><div class="ic">{icon(ic, 17, BURGUNDY)}</div><div><div class="lab">{label}</div>'
            f'<div class="val">{value}</div>{n}</div></div>')


def mini_kpis(items, cols=2):
    html = "".join(mini_kpi_html(*it) for it in items)
    st.markdown(f'<div class="kpis mini" style="grid-template-columns:repeat({cols}, minmax(0,1fr))">'
                f'{html}</div>', unsafe_allow_html=True)


def card_title(title, sub=None, right=None):
    s = f'<div class="s">{sub}</div>' if sub else ""
    r = f'<div class="r">{right}</div>' if right else ""
    st.markdown(f'<div class="ct"><div><div class="t">{title}</div>{s}</div>{r}</div>', unsafe_allow_html=True)


def section(title, ic=None, sub=None):
    i = icon(ic, 18, BURGUNDY) if ic else ""
    st.markdown(f'<div class="sec">{i}{title}</div>', unsafe_allow_html=True)
    if sub:
        st.markdown(f'<div class="sec-sub">{sub}</div>', unsafe_allow_html=True)


def note(text, ic="info", soft=False):
    st.markdown(f'<div class="note{" soft" if soft else ""}">{icon(ic, 16, BURGUNDY)}<div>{text}</div></div>',
                unsafe_allow_html=True)


def caption(text):
    st.markdown(f'<div class="cap">{text}</div>', unsafe_allow_html=True)


def mba_panel(n_sig, n_rules, n_items, min_q, top_rule):
    badge = (f'<span class="badge">{icon("triangle-alert", 12, BURGUNDY)} Perlu Perhatian</span>' if n_sig == 0
             else f'<span class="badge">{icon("circle-check", 12, BURGUNDY)} Ada aturan signifikan</span>')
    status = ("Belum ada bukti asosiasi yang signifikan; interpretasikan pasangan produk secara hati-hati."
              if n_sig == 0 else f"{n_sig} aturan tetap signifikan setelah koreksi FDR.")
    st.markdown(f"""<div class="panel-h"><div class="t">Market Basket Analysis</div>{badge}</div>
        <div style="display:flex;align-items:center;gap:18px"><div class="hero" style="white-space:nowrap">{n_sig}
        <small>/ {n_rules}</small></div><div class="hero-l">Aturan asosiasi signifikan setelah koreksi FDR.<br>
        <span style="color:{MUTED}">{status}</span></div></div>
        <div class="meta">{fnum(n_items)} frequent itemset · min support 0,2% · q-value terkecil {fnum(min_q, 3)}
        · lift tertinggi {fnum(top_rule[2], 2)} ({top_rule[0]} – {top_rule[1]})</div>""", unsafe_allow_html=True)


def seg_panel(pct, prof, n_members, k=3):
    """prof: dict nama -> (anggota, recency, frequency)."""
    bar = "".join(f'<div title="{s}: {fnum(pct[s], 1)}%" style="width:{pct[s]}%;background:{SEG_COLORS[s]}"></div>'
                  for s in SEG_ORDER)
    leg = "".join(f'<span><i style="background:{SEG_COLORS[s]}"></i>{s} <b>{fnum(pct[s], 1)}%</b>'
                  f'<span style="color:{MUTED};font-size:10.5px">({fnum(prof[s][0])})</span></span>' for s in SEG_ORDER)
    st.markdown(f"""<div class="panel-h"><div class="t">Customer Segmentation</div>
        <span class="badge">{icon("users", 12, BURGUNDY)} K-Means · K = {k}</span></div>
        <div style="display:flex;align-items:center;gap:18px">
        <div class="hero" style="white-space:nowrap">{k} <small>Segmen</small></div>
        <div style="flex:1"><div class="stack">{bar}</div><div class="leg">{leg}</div></div></div>
        <div class="meta">Rata-rata frequency: {" · ".join(f"{s} {fnum(prof[s][2], 2)}" for s in SEG_ORDER)}.
        Proporsi dari label klaster aktual {fnum(n_members)} anggota.</div>""", unsafe_allow_html=True)
