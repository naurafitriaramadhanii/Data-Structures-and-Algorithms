# -*- coding: utf-8 -*-
"""
theme.py - Tema "Dusk Gradient" untuk Spotify Data Explorer
===========================================================
Hanya mengatur TAMPILAN (CSS + warna grafik). Tidak menyentuh logika app.py.

Palet (dari gambar inspirasi):
    Wet Charcoal  #222023   Purple Seduction #522A6F   Plum   #93518F
    Lavender      #DDAAFF   Orchid #EAB7E3             Rose   #F29CB7
    Sun           #FBCF4F   Butter #FFF7B0             Cream  #FAEADD
    Lime (aksen)  #D2F26A

Font  : Syne (judul, lebar & tebal seperti "Gradient" di gambar 1)
        Hanken Grotesk (teks kecil / isi)
"""

import plotly.graph_objects as go
import plotly.io as pio
import plotly.express as px
import streamlit as st

LAV, ROSE, SUN, LIME = "#DDAAFF", "#F29CB7", "#FBCF4F", "#D2F26A"
CREAM, PURPLE, PLUM, CHAR = "#FAEADD", "#522A6F", "#93518F", "#222023"

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@600;700;800&family=Hanken+Grotesk:wght@300;400;500;600;700&display=swap');

:root{
  --char:#222023; --purple:#522A6F; --plum:#93518F; --lav:#DDAAFF; --orchid:#EAB7E3;
  --rose:#F29CB7; --sun:#FBCF4F; --butter:#FFF7B0; --cream:#FAEADD; --lime:#D2F26A;
  --ink:#1b1320;
  --glass:rgba(255,255,255,.06); --glass-bd:rgba(221,170,255,.20);
}

/* ---------- Font ---------- */
.stApp, .stApp p, .stApp label, .stApp li, .stApp input, .stApp textarea, .stApp button{
  font-family:'Hanken Grotesk',sans-serif;
}
.stApp h1, .stApp h2, .stApp h3, .stApp h4{
  font-family:'Syne',sans-serif !important;
  color:var(--cream);
  letter-spacing:-.02em;
}

/* ---------- Background gradient mesh ---------- */
.stApp{
  color:var(--cream);
  background:
    radial-gradient(60% 42% at 88% -6%, rgba(82,42,111,1) 0%, rgba(82,42,111,0) 72%),
    radial-gradient(45% 38% at 0% 28%, rgba(147,81,143,.50) 0%, rgba(147,81,143,0) 72%),
    radial-gradient(55% 45% at 102% 100%, rgba(251,207,79,.34) 0%, rgba(251,207,79,0) 72%),
    radial-gradient(60% 50% at -2% 104%, rgba(221,170,255,.42) 0%, rgba(221,170,255,0) 72%),
    radial-gradient(40% 32% at 58% 108%, rgba(242,156,183,.34) 0%, rgba(242,156,183,0) 72%),
    var(--char);
  background-attachment:fixed;
}
[data-testid="stHeader"]{ background:transparent; }
#MainMenu, footer{ visibility:hidden; }
.block-container{ padding-top:2.6rem; padding-bottom:4rem; }

/* ---------- Judul ---------- */
.stApp h1{ font-size:2.7rem; font-weight:800; line-height:1.1; }
.stApp h1::after{
  content:""; display:block; width:88px; height:6px; margin-top:.7rem; border-radius:99px;
  background:linear-gradient(90deg,var(--lav),var(--rose),var(--sun));
}
.stApp h2, .stApp h3{ font-weight:700; }
[data-testid="stCaptionContainer"]{ color:rgba(250,234,221,.68); }
hr{ border-color:var(--glass-bd) !important; }

/* ---------- Sidebar ---------- */
[data-testid="stSidebar"]{
  background:linear-gradient(185deg, rgba(34,32,35,.94) 0%, rgba(52,26,72,.94) 100%);
  border-right:1px solid var(--glass-bd);
  backdrop-filter:blur(18px);
}
[data-testid="stSidebar"] h1{ font-size:1.55rem; }
[data-testid="stSidebar"] h1::after{ width:56px; height:5px; }
[data-testid="stSidebar"] [role="radiogroup"]{ gap:.45rem; }
[data-testid="stSidebar"] [role="radiogroup"] > label{
  width:100%; padding:.6rem 1.1rem; border-radius:999px;
  background:var(--glass); border:1px solid var(--glass-bd);
  transition:background .2s, transform .2s, box-shadow .2s;
}
[data-testid="stSidebar"] [role="radiogroup"] > label > div:first-child{ display:none; }
[data-testid="stSidebar"] [role="radiogroup"] > label:hover{
  background:rgba(221,170,255,.16); transform:translateX(3px);
}
[data-testid="stSidebar"] [role="radiogroup"] > label:has(input:checked){
  background:var(--lime); border-color:var(--lime);
  box-shadow:0 8px 26px rgba(210,242,106,.28);
}
[data-testid="stSidebar"] [role="radiogroup"] > label:has(input:checked) p{
  color:var(--ink) !important; font-weight:700;
}

/* ---------- Kartu metrik ---------- */
[data-testid="stMetric"]{
  padding:1.1rem 1.3rem; border-radius:24px;
  background:linear-gradient(145deg, rgba(255,255,255,.10), rgba(255,255,255,.03));
  border:1px solid var(--glass-bd);
  box-shadow:0 12px 40px rgba(18,14,23,.38);
  backdrop-filter:blur(14px);
}
[data-testid="stMetricLabel"] p{ color:var(--lav); font-weight:600; font-size:.9rem; }
[data-testid="stMetricValue"]{
  font-family:'Syne',sans-serif; font-weight:700; color:var(--cream); font-size:1.75rem;
}

/* ---------- Tombol ---------- */
.stButton > button, .stDownloadButton > button,
[data-testid="stBaseButton-secondary"], [data-testid="stBaseButton-primary"]{
  background:var(--lime); color:var(--ink); border:0; border-radius:999px;
  padding:.55rem 1.7rem; font-weight:700;
  box-shadow:0 8px 24px rgba(210,242,106,.22);
  transition:transform .2s, box-shadow .2s, background .2s;
}
.stButton > button p, .stDownloadButton > button p{ color:var(--ink) !important; font-weight:700; }
.stButton > button:hover, .stDownloadButton > button:hover,
[data-testid="stBaseButton-secondary"]:hover{
  background:#E2FA8A; color:var(--ink); border:0;
  transform:translateY(-2px); box-shadow:0 14px 32px rgba(210,242,106,.40);
}
.stButton > button:active{ transform:translateY(0); }

/* ---------- Tab = chip ---------- */
.stTabs [data-baseweb="tab-list"]{ gap:.5rem; flex-wrap:wrap; background:transparent; border-bottom:0; }
.stTabs [data-baseweb="tab"]{
  height:auto; padding:.45rem 1.15rem; border-radius:999px;
  background:var(--glass); border:1px solid var(--glass-bd); color:var(--cream);
  transition:background .2s;
}
.stTabs [data-baseweb="tab"]:hover{ background:rgba(221,170,255,.18); }
.stTabs [aria-selected="true"]{ background:var(--lime); border-color:var(--lime); }
.stTabs [aria-selected="true"] p{ color:var(--ink) !important; font-weight:700; }
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"]{ display:none; }

/* ---------- Input ---------- */
.stTextInput [data-baseweb="input"], .stNumberInput [data-baseweb="input"],
[data-baseweb="select"] > div{
  background:rgba(255,255,255,.07) !important; border:1px solid var(--glass-bd) !important;
  border-radius:16px !important; color:var(--cream);
}
.stTextInput input, .stNumberInput input{ background:transparent !important; color:var(--cream); }
.stTextInput [data-baseweb="input"]:focus-within, [data-baseweb="select"] > div:focus-within{
  border-color:var(--rose) !important; box-shadow:0 0 0 3px rgba(242,156,183,.22) !important;
}
[data-baseweb="popover"] [data-baseweb="menu"], [data-baseweb="popover"] ul{
  background:#2c1c3b !important; border:1px solid var(--glass-bd); border-radius:16px;
}
[data-baseweb="popover"] li:hover{ background:rgba(221,170,255,.20) !important; }

/* ---------- Tabel, grafik, kode, notifikasi ---------- */
[data-testid="stDataFrame"]{
  border-radius:20px; overflow:hidden; border:1px solid var(--glass-bd);
  box-shadow:0 12px 40px rgba(18,14,23,.38);
}
[data-testid="stPlotlyChart"]{
  padding:.8rem; border-radius:26px;
  background:linear-gradient(145deg, rgba(255,255,255,.08), rgba(255,255,255,.02));
  border:1px solid var(--glass-bd); box-shadow:0 12px 40px rgba(18,14,23,.38);
}
[data-testid="stCode"], [data-testid="stCode"] pre{
  background:rgba(18,14,23,.62) !important; border-radius:18px; color:var(--cream);
}
[data-testid="stCode"]{ border:1px solid var(--glass-bd); }
[data-testid="stAlert"]{
  border-radius:18px; border:1px solid var(--glass-bd); backdrop-filter:blur(10px);
}

/* ---------- Graphviz (Tree & BST): garis & teks agar terbaca di tema gelap ---------- */
[data-testid="stGraphVizChart"]{
  padding:1rem; border-radius:26px; overflow:auto;
  background:linear-gradient(145deg, rgba(255,255,255,.08), rgba(255,255,255,.02));
  border:1px solid var(--glass-bd);
}
[data-testid="stGraphVizChart"] g.graph > polygon{ fill:transparent !important; }
[data-testid="stGraphVizChart"] .edge path{ stroke:var(--lav) !important; }
[data-testid="stGraphVizChart"] .edge polygon{ fill:var(--lav) !important; stroke:var(--lav) !important; }
[data-testid="stGraphVizChart"] .edge text{ fill:var(--cream) !important; }
[data-testid="stGraphVizChart"] .node path, [data-testid="stGraphVizChart"] .node polygon,
[data-testid="stGraphVizChart"] .node ellipse{ stroke:var(--purple) !important; }
[data-testid="stGraphVizChart"] .node text{ fill:var(--ink) !important; font-family:'Hanken Grotesk',sans-serif; }

/* ---------- Scrollbar ---------- */
::-webkit-scrollbar{ width:10px; height:10px; }
::-webkit-scrollbar-thumb{ background:rgba(221,170,255,.35); border-radius:99px; }
::-webkit-scrollbar-track{ background:transparent; }

@media (max-width:640px){
  .stApp h1{ font-size:2rem; }
  [data-testid="stMetricValue"]{ font-size:1.4rem; }
}
"""


def _plotly_theme():
    """Warna & font grafik Plotly mengikuti palet (tanpa mengubah kode px.* di app.py)."""
    tpl = go.layout.Template()
    tpl.layout = dict(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Hanken Grotesk, sans-serif", color=CREAM, size=13),
        title=dict(font=dict(family="Syne, sans-serif", size=18, color=CREAM)),
        colorway=[LAV, ROSE, SUN, LIME, PLUM, "#EAB7E3", "#FFF7B0"],
        xaxis=dict(gridcolor="rgba(250,234,221,.08)", linecolor="rgba(250,234,221,.25)",
                   zerolinecolor="rgba(250,234,221,.15)"),
        yaxis=dict(gridcolor="rgba(250,234,221,.08)", linecolor="rgba(250,234,221,.25)",
                   zerolinecolor="rgba(250,234,221,.15)"),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
        hoverlabel=dict(bgcolor=PURPLE, font=dict(color=CREAM, family="Hanken Grotesk, sans-serif")),
        colorscale=dict(sequential=[[0, PURPLE], [0.5, ROSE], [1, SUN]]),
    )
    pio.templates["dusk_gradient"] = tpl
    pio.templates.default = "dusk_gradient"
    px.defaults.template = "dusk_gradient"


def _patch_plotly_chart():
    """st.plotly_chart bawaan menimpa warna dengan tema Streamlit; matikan agar template di atas dipakai."""
    if getattr(st.plotly_chart, "_dusk_patched", False):
        return
    original = st.plotly_chart

    def themed(figure_or_data, *args, **kwargs):
        kwargs.setdefault("theme", None)
        return original(figure_or_data, *args, **kwargs)

    themed._dusk_patched = True
    st.plotly_chart = themed


def apply():
    """Panggil SEKALI, tepat setelah st.set_page_config(...)."""
    st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)
    _plotly_theme()
    _patch_plotly_chart()
