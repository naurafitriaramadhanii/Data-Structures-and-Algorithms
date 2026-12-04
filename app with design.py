# -*- coding: utf-8 -*-
"""
SPOTIFY DATA EXPLORER - Streamlit Web App
=========================================
Fitur : Statistik, Searching (Linear Search), Sorting (Bubble/Selection/
        Insertion/Merge/Quick), Tree (Genre -> Artis -> Lagu) dan BST.
Tema  : "Dusk Gradient" (CSS + warna grafik ada di bagian TEMA di bawah).

Cara menjalankan:
    pip install streamlit pandas numpy plotly
    streamlit run app.py

Letakkan file `spotify_data.csv` di folder yang sama dengan app.py
"""

import glob
import html as html_lib
import io
import json
import math
import os
import random
import re
import tempfile
import time
import urllib.request

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

st.set_page_config(page_title="Spotify Data Explorer", page_icon="🎵", layout="wide")

# =====================================================================
# TEMA "DUSK GRADIENT"  (hanya tampilan: CSS + warna grafik, tanpa mengubah logika)
# Palet : Wet Charcoal #222023, Purple Seduction #522A6F, Plum #93518F, Lavender #DDAAFF,
#         Rose #F29CB7, Sun #FBCF4F, Cream #FAEADD, Lime (aksen) #D2F26A
# Font  : Syne (judul) + Hanken Grotesk (isi)
# =====================================================================
LAV, ROSE, SUN, LIME = "#DDAAFF", "#F29CB7", "#FBCF4F", "#D2F26A"
CREAM, PURPLE, PLUM, CHAR = "#FAEADD", "#522A6F", "#93518F", "#222023"
SCALE = [[0, PURPLE], [0.5, ROSE], [1, SUN]]  # skala warna heatmap / bubble
PIE_COLORS = [LAV, ROSE, SUN, LIME, PLUM, "#EAB7E3", "#FFF7B0", "#B07CE0", "#F7B38A", "#8FD6C8", "#C9A0DC", "#9AA0FF", "#F5E1A4", "#D98FB0", "#7C5CBF"]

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
.stApp h1{ font-size:2.7rem; font-weight:800; line-height:1.1; padding-bottom:.2rem; }
.stApp h1::after{
  content:""; display:block; width:100%; height:6px; margin-top:.7rem; border-radius:99px;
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
/* semua tulisan di sidebar = putih */
[data-testid="stSidebar"] *{ color:#FFFFFF !important; }
[data-testid="stSidebar"] h1{ font-size:1.55rem; padding-bottom:.2rem; }
[data-testid="stSidebar"] h1::after{ width:100%; height:5px; }
[data-testid="stSidebar"] [role="radiogroup"]{ gap:.45rem; }
[data-testid="stSidebar"] [role="radiogroup"] label{
  width:100%; padding:.6rem 1.1rem; border-radius:999px; cursor:pointer;
  background:var(--glass); border:1px solid var(--glass-bd);
  transition:background .2s, transform .2s, box-shadow .2s;
}
/* sembunyikan bulatan radio bawaan */
[data-testid="stSidebar"] [role="radiogroup"] label > div:first-child,
[data-testid="stSidebar"] [data-baseweb="radio"] > div:first-child{ display:none !important; }
[data-testid="stSidebar"] [role="radiogroup"] label:hover{
  background:rgba(221,170,255,.18); transform:translateX(3px);
}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked){
  background:linear-gradient(90deg, var(--plum), var(--purple));
  border-color:var(--lav);
  box-shadow:0 8px 26px rgba(221,170,255,.30);
}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p{ font-weight:700; }

/* ---------- Kartu metrik ---------- */
[data-testid="stMetric"]{
  padding:1.1rem 1.3rem; border-radius:24px;
  background:linear-gradient(145deg, rgba(255,255,255,.10), rgba(255,255,255,.03));
  border:1px solid var(--glass-bd);
  box-shadow:0 12px 40px rgba(18,14,23,.38);
  backdrop-filter:blur(14px);
}
[data-testid="stMetricLabel"] p{ color:var(--lav); font-weight:600; font-size:.9rem; }
[data-testid="stMetricValue"], [data-testid="stMetricValue"] > div{
  font-family:'Syne',sans-serif; font-weight:700; color:var(--cream); font-size:1.5rem;
  white-space:nowrap; overflow:visible !important; text-overflow:clip !important;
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
  [data-testid="stMetricValue"], [data-testid="stMetricValue"] > div{ font-size:1.3rem; }
}

/* =====================================================
   PERBAIKAN: teks terbaca, tab, input, info box, kartu metrik
   (diletakkan paling bawah agar menimpa aturan di atas)
   ===================================================== */

/* ---------- Label widget & checkbox ---------- */
[data-testid="stWidgetLabel"] p, [data-testid="stWidgetLabel"] label,
[data-testid="stCheckbox"] p{
  color:var(--cream) !important;
}

/* ---------- Kotak input teks: latar krem, teks HITAM ---------- */
.stTextInput [data-baseweb="input"],
[data-testid="stTextInputRootElement"]{
  background:var(--cream) !important;
  border:1.5px solid var(--lav) !important;
  border-radius:16px !important;
}
/* jika kotak dibungkus bertingkat, hanya pembungkus terluar yang diberi latar & garis */
[data-testid="stTextInputRootElement"] [data-baseweb="input"],
[data-testid="stTextInputRootElement"] [data-baseweb="base-input"]{
  background:transparent !important; border:0 !important; box-shadow:none !important;
}
.stTextInput [data-baseweb="input"]:focus-within,
[data-testid="stTextInputRootElement"]:focus-within{
  border-color:var(--rose) !important;
  box-shadow:0 0 0 3px rgba(242,156,183,.35) !important;
}
.stTextInput [data-baseweb="base-input"], .stTextInput input{
  background:transparent !important;
  color:#111111 !important;
  -webkit-text-fill-color:#111111 !important;
  caret-color:#111111 !important;
}
.stTextInput input::placeholder{ color:rgba(17,17,17,.45) !important; -webkit-text-fill-color:rgba(17,17,17,.45) !important; }
[data-testid="InputInstructions"], [data-testid="InputInstructions"] *{ color:rgba(27,19,32,.60) !important; }

/* ---------- Tab: teks PUTIH, chip rapi, tanpa garis merah/abu ---------- */
[data-baseweb="tab-highlight"], [data-baseweb="tab-border"]{ display:none !important; }
[role="tablist"]{ border-bottom:0 !important; box-shadow:none !important; gap:.5rem !important; flex-wrap:wrap; }
[role="tablist"] > div:empty{ display:none !important; }
[role="tab"]{
  height:auto !important; padding:.5rem 1.3rem !important; border-radius:999px !important;
  background:rgba(255,255,255,.08) !important;
  border:1px solid rgba(221,170,255,.28) !important;
  box-shadow:none !important;
}
[role="tab"]::before, [role="tab"]::after{ display:none !important; }
[role="tab"]:not([aria-selected="true"]), [role="tab"]:not([aria-selected="true"]) *{
  color:#FFFFFF !important; font-weight:600 !important;
}
[role="tab"]:not([aria-selected="true"]):hover{ background:rgba(221,170,255,.22) !important; }
[role="tab"][aria-selected="true"]{
  background:var(--lime) !important; border-color:var(--lime) !important;
  box-shadow:0 6px 20px rgba(210,242,106,.35) !important;
}
[role="tab"][aria-selected="true"], [role="tab"][aria-selected="true"] *{
  color:var(--ink) !important; font-weight:700 !important;
}

/* ---------- Info box (st.info) ---------- */
[data-testid="stAlert"]{
  background:linear-gradient(135deg, rgba(221,170,255,.16), rgba(242,156,183,.10)) !important;
  border:1px solid rgba(221,170,255,.40) !important;
  border-radius:18px !important;
}
[data-testid="stAlertContainer"]{ background:transparent !important; }
[data-testid="stAlert"] *{ color:var(--cream) !important; }
[data-testid="stAlert"] svg{ fill:var(--lav) !important; }

/* ---------- Dropdown & slider (sekalian, supaya tidak gelap) ---------- */
[data-baseweb="select"] div, [data-baseweb="select"] span{ color:var(--cream) !important; }
[data-baseweb="popover"] li, [data-baseweb="popover"] li *{ color:var(--cream) !important; }
[data-testid="stSliderThumbValue"], [data-testid="stTickBarMin"], [data-testid="stTickBarMax"]{ color:var(--cream) !important; }

/* ---------- Kartu metrik: lebih menyala ---------- */
[data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(1) [data-testid="stMetric"],
[data-testid="stHorizontalBlock"] > [data-testid="column"]:nth-child(1) [data-testid="stMetric"]{ --acc:#DDAAFF; --acc2:#F29CB7; }
[data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(2) [data-testid="stMetric"],
[data-testid="stHorizontalBlock"] > [data-testid="column"]:nth-child(2) [data-testid="stMetric"]{ --acc:#F29CB7; --acc2:#FBCF4F; }
[data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(3) [data-testid="stMetric"],
[data-testid="stHorizontalBlock"] > [data-testid="column"]:nth-child(3) [data-testid="stMetric"]{ --acc:#FBCF4F; --acc2:#D2F26A; }
[data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(4) [data-testid="stMetric"],
[data-testid="stHorizontalBlock"] > [data-testid="column"]:nth-child(4) [data-testid="stMetric"]{ --acc:#D2F26A; --acc2:#DDAAFF; }

[data-testid="stMetric"]{
  --acc:#DDAAFF; --acc2:#F29CB7;
  border:2px solid transparent !important;
  background:
    radial-gradient(120% 140% at 0% 0%, color-mix(in srgb, var(--acc) 30%, transparent) 0%, transparent 60%) padding-box,
    linear-gradient(145deg, #3a2250, #231a2e) padding-box,
    linear-gradient(135deg, var(--acc), var(--acc2)) border-box !important;
  box-shadow:
    0 0 0 1px color-mix(in srgb, var(--acc) 25%, transparent),
    0 10px 34px color-mix(in srgb, var(--acc) 38%, transparent),
    0 0 52px color-mix(in srgb, var(--acc2) 22%, transparent) !important;
  transition:transform .25s, box-shadow .25s;
}
[data-testid="stMetric"]:hover{
  transform:translateY(-5px);
  box-shadow:
    0 0 0 1px color-mix(in srgb, var(--acc) 45%, transparent),
    0 16px 44px color-mix(in srgb, var(--acc) 55%, transparent),
    0 0 70px color-mix(in srgb, var(--acc2) 35%, transparent) !important;
}
[data-testid="stMetricLabel"] p{ color:var(--acc) !important; font-weight:700 !important; letter-spacing:.02em; }
[data-testid="stMetricValue"], [data-testid="stMetricValue"] > div{
  color:#FFFFFF !important; font-size:1.7rem !important;
  text-shadow:0 0 18px color-mix(in srgb, var(--acc) 70%, transparent);
}

/* ---------- Tabel bertema (fungsi show_table) ---------- */
.stApp .dz-wrap{
  overflow:auto; border-radius:22px; margin:.4rem 0 1rem;
  border:1px solid rgba(221,170,255,.30);
  background:linear-gradient(145deg, rgba(255,255,255,.07), rgba(255,255,255,.02)), rgba(34,26,46,.80);
  box-shadow:0 14px 44px rgba(18,14,23,.45), 0 0 44px rgba(221,170,255,.14);
}
.stApp .dz-wrap .dz-table{
  width:100%; border-collapse:separate !important; border-spacing:0; font-size:.95rem;
  color:var(--cream); background:transparent !important; border:0 !important; margin:0;
}
/* header gradient: lavender -> rose -> sun */
.stApp .dz-wrap .dz-table thead{
  position:sticky; top:0; z-index:2;
  background:linear-gradient(90deg, #DDAAFF 0%, #F29CB7 55%, #FBCF4F 100%) !important;
}
.stApp .dz-wrap .dz-table th{
  padding:.85rem 1rem !important; text-align:left; white-space:nowrap;
  background:transparent !important; border:0 !important; color:var(--ink) !important;
  font-family:'Syne',sans-serif; font-weight:700; font-size:.78rem;
  letter-spacing:.07em; text-transform:uppercase;
}
/* baris: kaca gelap, zebra lavender, hover lime */
.stApp .dz-wrap .dz-table td{
  padding:.7rem 1rem !important; color:var(--cream) !important;
  background:transparent !important; border:0 !important;
  border-bottom:1px solid rgba(221,170,255,.12) !important;
}
.stApp .dz-wrap .dz-table tbody tr:nth-child(even) td{ background:rgba(221,170,255,.07) !important; }
.stApp .dz-wrap .dz-table tbody tr:hover td{ background:rgba(210,242,106,.13) !important; }
.stApp .dz-wrap .dz-table tbody tr:last-child td{ border-bottom:0 !important; }
.stApp .dz-wrap .dz-table th.dz-idx{ text-align:center; width:3rem; }
.stApp .dz-wrap .dz-table td.dz-idx{ text-align:center; color:var(--lav) !important; font-weight:600; }
.stApp .dz-wrap .dz-table th.dz-num, .stApp .dz-wrap .dz-table td.dz-num{
  text-align:right; font-variant-numeric:tabular-nums;
}
.dz-pill{ display:inline-block; padding:.12rem .75rem; border-radius:999px; font-weight:700; font-size:.82rem; }
.dz-genre{ background:rgba(221,170,255,.18); color:var(--lav); border:1px solid rgba(221,170,255,.38); }
.dz-pop{ background:var(--lime); color:var(--ink); box-shadow:0 4px 14px rgba(210,242,106,.28); }

/* ---------- Nama pembuat (di bawah judul Home) ---------- */
.team{ display:flex; flex-wrap:wrap; align-items:center; gap:.6rem; margin:.3rem 0 1.4rem; }
.team em.team-label{ font-style:normal; color:rgba(250,234,221,.70); font-size:.9rem; margin-right:.2rem; }
.team .team-chip{
  display:inline-flex; align-items:center; gap:.55rem; padding:.42rem 1.05rem; border-radius:999px;
  background:rgba(255,255,255,.07); border:1px solid var(--c); color:#FFFFFF;
  font-weight:600; font-size:.92rem;
  box-shadow:0 0 18px color-mix(in srgb, var(--c) 30%, transparent);
}
.team .team-chip::before{ content:""; width:.55rem; height:.55rem; border-radius:50%; background:var(--c); }
.team .c0{ --c:#DDAAFF; } .team .c1{ --c:#F29CB7; } .team .c2{ --c:#FBCF4F; }
.team .c3{ --c:#D2F26A; } .team .c4{ --c:#EAB7E3; }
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


def apply_theme():
    """Dipanggil SEKALI, tepat setelah st.set_page_config(...)."""
    st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)
    _plotly_theme()
    _patch_plotly_chart()


apply_theme()

DEFAULT_CSV = "spotify_data.csv"
PART_PATTERN = "spotify_data_part_*.csv*"   # .csv atau .csv.gz
GITHUB_REPO = "naurafitriaramadhanii/Data-Structures-and-Algorithms"  # fallback: unduh data dari repo ini
GITHUB_BRANCH = "main"
# urutan kolom file asli (dipakai jika salah satu part tidak punya header)
ALL_COLS = ["idx", "artist_name", "track_name", "track_id", "popularity", "year", "genre",
            "danceability", "energy", "key", "loudness", "mode", "speechiness", "acousticness",
            "instrumentalness", "liveness", "valence", "tempo", "duration_ms", "time_signature"]
USE_COLS = ["artist_name", "track_name", "popularity", "year", "genre"]
DISPLAY_COLS = ["track_name", "artist_name", "genre", "year", "popularity"]

# Kunci sorting = (nilai << SHIFT) | indeks_baris  -> semua kunci unik, sorting
# jadi murni membandingkan integer (cepat) dan indeks baris tetap terbawa.
SHIFT = 21
MASK = (1 << SHIFT) - 1
BIG = 1 << 20  # dipakai untuk membalik urutan (descending)

TEAM = ["Vione - 17", "Stella - 19", "Arivina - 26", "Ais - 28", "Naura - 37"]  # pembuat aplikasi


# =====================================================================
# 1. LOAD DATA
# =====================================================================
class Dataset:
    """Menyimpan DataFrame + list Python (untuk algoritma manual) + agregat."""

    def __init__(self, df: pd.DataFrame):
        self.df = df
        self.n = len(df)
        # list Python untuk Linear Search (huruf kecil agar case-insensitive)
        self.tracks_l = df["track_name"].str.lower().tolist()
        self.artists_l = df["artist_name"].str.lower().tolist()
        self.genres = df["genre"].tolist()
        self.pops = df["popularity"].tolist()
        self.years = df["year"].tolist()
        # agregat (untuk halaman Home)
        self.artist_counts = df["artist_name"].value_counts()
        self.year_counts = df.groupby("year").size().rename("jumlah").reset_index()
        self.genre_stats = (
            df.groupby("genre", observed=True)["popularity"]
            .agg(rata_rata="mean", jumlah_lagu="count")
            .reset_index()
        )
        self.genre_list = sorted(self.genre_stats["genre"].astype(str).tolist())
        # agregat tambahan untuk "Eksplorasi Visualisasi" di Home (dihitung sekali)
        self.year_pop = df.groupby("year", observed=True)["popularity"].mean().rename("rata_rata").reset_index()
        pop_counts = np.bincount(df["popularity"].to_numpy().astype(np.int64), minlength=101)
        self.pop_hist = pd.DataFrame({"popularity": np.arange(len(pop_counts)), "jumlah": pop_counts})
        top_g = self.genre_stats.nlargest(12, "jumlah_lagu")["genre"].astype(str).tolist()
        heat = df[df["genre"].isin(top_g)].groupby(["genre", "year"], observed=True).size().unstack(fill_value=0)
        heat.index = heat.index.astype(str)
        self.heat = heat.loc[[g for g in top_g if g in heat.index]]
        self.sample = df.sample(min(150_000, len(df)), random_state=42)  # untuk box plot
        self.tree = None  # dibangun lazy di halaman Tree


def _clean(df: pd.DataFrame) -> pd.DataFrame:
    df = df[USE_COLS].copy()
    df["artist_name"] = df["artist_name"].fillna("Unknown Artist").astype(str)
    df["track_name"] = df["track_name"].fillna("Unknown Track").astype(str)
    df["genre"] = df["genre"].astype(str).astype("category")
    df["popularity"] = df["popularity"].astype("int16")
    df["year"] = df["year"].astype("int16")
    return df.reset_index(drop=True)


def _read_part(src) -> pd.DataFrame:
    """Baca satu file CSV. Jika file tidak punya header (mis. part 2), kolom diberi nama manual."""
    def rewind():
        if hasattr(src, "seek"):
            src.seek(0)

    head = pd.read_csv(src, nrows=0)
    rewind()
    if all(c in head.columns for c in USE_COLS):
        df = pd.read_csv(src, usecols=USE_COLS)
    else:
        df = pd.read_csv(src, header=None, names=ALL_COLS[: len(head.columns)], usecols=USE_COLS)
    return df


@st.cache_resource(show_spinner="Memuat dataset & menyiapkan struktur data (sekali saja)...")
def get_dataset(paths: tuple = (), files: tuple = ()) -> Dataset:
    """paths = tuple path file; files = tuple bytes (hasil upload). Semua part digabung."""
    parts = [_read_part(p) for p in paths] + [_read_part(io.BytesIO(b)) for b in files]
    raw = pd.concat(parts, ignore_index=True)
    return Dataset(_clean(raw))


def _natural_key(p):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", str(p))]


def _app_dir():
    return os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()


def _walk_files(base, suffix):
    """Telusuri semua subfolder (kecuali folder tersembunyi / virtualenv)."""
    skip = {"node_modules", "site-packages", "venv", "env", "__pycache__"}
    for root, dirs, files in os.walk(base):
        dirs[:] = [d for d in dirs if not d.startswith(".") and d not in skip]
        for f in files:
            if f.lower().endswith(suffix):
                yield os.path.join(root, f)


def notebook_csv_names(base):
    """Baca semua file .ipynb di repo, ambil nama file CSV (spotify*.csv) yang disebut di dalam sel-selnya."""
    names = set()
    for nb_path in _walk_files(base, ".ipynb"):
        try:
            with open(nb_path, encoding="utf-8") as f:
                nb = json.load(f)
        except Exception:
            continue
        for cell in nb.get("cells", []):
            src = cell.get("source", "")
            src = "".join(src) if isinstance(src, list) else src
            src = src.replace("\\", "/")
            for m in re.findall(r"[\w.\-]+\.csv(?:\.gz)?", src, flags=re.I):
                if "spotify" in m.lower():
                    names.add(m.lower())
    return names


def find_csv_files(path: str):
    """Urutan pencarian: (1) path/pola dari sidebar, (2) nama file yang disebut di ipynb,
    (3) spotify_data_part_*.csv di semua subfolder, (4) spotify_data.csv di semua subfolder."""
    here = _app_dir()
    bases = [".", here]

    # (1) path / pola yang diketik di sidebar
    for base in bases:
        cand = os.path.join(base, path)
        if any(ch in path for ch in "*?["):
            hits = sorted(glob.glob(cand), key=_natural_key)
            if hits:
                return hits
        elif os.path.isfile(cand):
            return [cand]

    all_csv = list(dict.fromkeys(os.path.abspath(f) for b in bases for f in _walk_files(b, (".csv", ".csv.gz"))))

    # (2) nama file yang disebut di notebook
    wanted = notebook_csv_names(here)
    hits = [f for f in all_csv if os.path.basename(f).lower() in wanted]
    parts = [f for f in hits if "part" in os.path.basename(f).lower()]
    if parts or hits:
        return sorted(parts or hits, key=_natural_key)

    # (3) & (4) pola standar
    parts = [f for f in all_csv if re.fullmatch(r"spotify_data_part_\d+\.csv(\.gz)?", os.path.basename(f).lower())]
    if parts:
        return sorted(parts, key=_natural_key)
    single = [f for f in all_csv if os.path.basename(f).lower() in (DEFAULT_CSV, DEFAULT_CSV + ".gz")]
    return single


@st.cache_resource(show_spinner="Mengunduh data dari GitHub...")
def download_from_github(repo: str, branch: str):
    """Fallback: cari file spotify*.csv di repo GitHub lalu unduh ke folder sementara.
    Jika tidak ada file, raise error (hasil kosong TIDAK di-cache)."""
    api = f"https://api.github.com/repos/{repo}/git/trees/{branch}?recursive=1"
    req = urllib.request.Request(api, headers={"User-Agent": "spotify-streamlit-app"})
    with urllib.request.urlopen(req, timeout=60) as r:
        tree = json.load(r)["tree"]
    blobs = [t["path"] for t in tree if t["type"] == "blob"]
    paths = [p for p in blobs if re.search(r"spotify.*\.csv(\.gz)?$", p, re.I)]
    if not paths:
        raise FileNotFoundError(
            f"Repo '{repo}' branch '{branch}' berisi {len(blobs)} file tetapi tidak ada spotify*.csv. "
            f"File yang terlihat: {', '.join(blobs[:12]) or '(kosong)'}"
        )
    parts = [p for p in paths if "part" in os.path.basename(p).lower()]
    chosen = sorted(parts or paths, key=_natural_key)
    out_dir = os.path.join(tempfile.gettempdir(), "spotify_data_cache")
    os.makedirs(out_dir, exist_ok=True)
    local = []
    for rel in chosen:
        dest = os.path.join(out_dir, os.path.basename(rel))
        if not os.path.exists(dest):
            url = f"https://raw.githubusercontent.com/{repo}/{branch}/{rel}"
            urllib.request.urlretrieve(url, dest)
        local.append(dest)
    return tuple(local)


# =====================================================================
# 2. ALGORITMA SEARCHING
# =====================================================================
def linear_search(items, query, exact=False, stop_first=False):
    """Linear Search. Return (daftar_indeks, jumlah_perbandingan, waktu_detik)."""
    t0 = time.perf_counter()
    found = []
    comps = len(items)
    if exact:
        for i, s in enumerate(items):
            if s == query:
                found.append(i)
                if stop_first:
                    comps = i + 1
                    break
    else:
        for i, s in enumerate(items):
            if query in s:
                found.append(i)
                if stop_first:
                    comps = i + 1
                    break
    return found, comps, time.perf_counter() - t0


def combined_search(ds: Dataset, genre, y_min, y_max, min_pop):
    """Searching kombinasi: genre + rentang tahun + popularitas minimum."""
    t0 = time.perf_counter()
    found, comps = [], 0
    for i, (g, y, p) in enumerate(zip(ds.genres, ds.years, ds.pops)):
        if genre:
            comps += 1
            if g != genre:
                continue
        comps += 1
        if y < y_min or y > y_max:
            continue
        if min_pop > 0:
            comps += 1
            if p < min_pop:
                continue
        found.append(i)
    return found, comps, time.perf_counter() - t0


def binary_search(arr, target):
    lo, hi, comps = 0, len(arr) - 1, 0
    while lo <= hi:
        mid = (lo + hi) // 2
        comps += 1
        if arr[mid] == target:
            return mid, comps
        if arr[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1, comps


# =====================================================================
# 3. ALGORITMA SORTING (semua mengurutkan ASCENDING, return (list, perbandingan))
# =====================================================================
def bubble_sort(arr, k=None):
    """Bubble Sort. Jika k diisi, hanya k putaran pertama dijalankan:
    k elemen terkecil sudah berada di depan dengan urutan yang benar."""
    a = list(arr)
    n = len(a)
    passes = n - 1 if k is None else min(k, n - 1)
    comps = 0
    for i in range(passes):
        swapped = False
        for j in range(n - 1, i, -1):
            if a[j] < a[j - 1]:
                a[j], a[j - 1] = a[j - 1], a[j]
                swapped = True
        comps += n - 1 - i
        if not swapped:
            break
    return a, comps


def selection_sort(arr, k=None):
    """Selection Sort. Jika k diisi, hanya k iterasi pertama (top-K)."""
    a = list(arr)
    n = len(a)
    passes = n - 1 if k is None else min(k, n - 1)
    comps = 0
    for i in range(passes):
        m, mi = a[i], i
        for j in range(i + 1, n):
            if a[j] < m:
                m, mi = a[j], j
        a[i], a[mi] = a[mi], a[i]
        comps += n - 1 - i
    return a, comps


def insertion_sort(arr):
    a = list(arr)
    comps = 0
    for i in range(1, len(a)):
        key = a[i]
        j = i - 1
        while j >= 0:
            comps += 1
            if a[j] > key:
                a[j + 1] = a[j]
                j -= 1
            else:
                break
        a[j + 1] = key
    return a, comps


def merge_sort(arr):
    comps = [0]

    def ms(a):
        if len(a) <= 1:
            return a
        mid = len(a) // 2
        left, right = ms(a[:mid]), ms(a[mid:])
        res, i, j = [], 0, 0
        nl, nr = len(left), len(right)
        while i < nl and j < nr:
            if left[i] <= right[j]:
                res.append(left[i])
                i += 1
            else:
                res.append(right[j])
                j += 1
        comps[0] += len(res)  # jumlah iterasi perbandingan pada penggabungan ini
        res.extend(left[i:])
        res.extend(right[j:])
        return res

    return ms(list(arr)), comps[0]


def quick_sort(arr):
    a = list(arr)
    comps = 0
    rnd = random.Random(1)
    stack = [(0, len(a) - 1)]
    while stack:
        lo, hi = stack.pop()
        if lo >= hi:
            continue
        p = rnd.randint(lo, hi)
        a[p], a[hi] = a[hi], a[p]
        pivot, i = a[hi], lo
        for j in range(lo, hi):
            if a[j] < pivot:
                a[i], a[j] = a[j], a[i]
                i += 1
        a[i], a[hi] = a[hi], a[i]
        comps += hi - lo
        stack.append((lo, i - 1))
        stack.append((i + 1, hi))
    return a, comps


def python_sorted(arr):
    return sorted(arr), 0  # Timsort bawaan Python (pembanding, tidak dihitung perbandingannya)


ALGOS = {
    "Bubble Sort": bubble_sort,
    "Selection Sort": selection_sort,
    "Insertion Sort": insertion_sort,
    "Merge Sort": merge_sort,
    "Quick Sort": quick_sort,
    "Python sorted() (Timsort)": python_sorted,
}
COMPLEXITY = {
    "Bubble Sort": "O(n²)",
    "Selection Sort": "O(n²)",
    "Insertion Sort": "O(n²)",
    "Merge Sort": "O(n log n)",
    "Quick Sort": "O(n log n) rata-rata",
    "Python sorted() (Timsort)": "O(n log n)",
}


def make_keys(values, idxs, descending=True):
    v = np.asarray(values, dtype=np.int64)
    if descending:
        v = BIG - v
    return ((v << SHIFT) | np.asarray(idxs, dtype=np.int64)).tolist()


def decode_idx(keys):
    return [k & MASK for k in keys]


def timed(fn, *args, **kwargs):
    t0 = time.perf_counter()
    out, comps = fn(*args, **kwargs)
    return out, comps, time.perf_counter() - t0


def sample_idx(n_total, n, seed=42):
    rng = np.random.default_rng(seed)
    return rng.choice(n_total, size=min(n, n_total), replace=False)


def ms(sec):
    return f"{sec * 1000:,.2f} ms"


# =====================================================================
# 4. STRUKTUR TREE & BST
# =====================================================================
class TreeNode:
    """Node Hierarchical Tree: root -> genre -> artis -> lagu."""

    __slots__ = ("name", "kind", "count", "children", "extra")

    def __init__(self, name, kind, count=0, extra=None):
        self.name, self.kind, self.count = name, kind, count
        self.children = {}
        self.extra = extra

    def add_child(self, node):
        self.children[node.name] = node
        return node

    def label(self, emoji=True):
        icons = {"root": "🎧 ", "genre": "🎼 ", "artist": "🎤 ", "track": "🎵 "} if emoji else {}
        ic = icons.get(self.kind, "")
        if self.kind == "root":
            return f"{ic}{self.name} ({self.count:,} lagu)"
        if self.kind == "genre":
            return f"{ic}{self.name} ({self.count:,} lagu)"
        if self.kind == "artist":
            return f"{ic}{self.name} ({self.count:,} lagu)"
        return f"{ic}{self.name} | pop {self.count}, {self.extra}"


def build_genre_artist_tree(df: pd.DataFrame) -> TreeNode:
    """Genre -> Artis dibangun dari seluruh data. Lagu ditambahkan lazy (lihat attach_songs)."""
    root = TreeNode("Spotify", "root", count=len(df))
    g = df.groupby(["genre", "artist_name"], observed=True).size()
    for (genre, artist), cnt in g.items():
        if cnt == 0:
            continue
        gnode = root.children.get(genre)
        if gnode is None:
            gnode = root.add_child(TreeNode(genre, "genre"))
        gnode.count += int(cnt)
        gnode.add_child(TreeNode(artist, "artist", count=int(cnt)))
    return root


def attach_songs(artist_node: TreeNode, rows: pd.DataFrame):
    if artist_node.children:
        return
    for i, r in enumerate(rows.itertuples(index=False)):
        name = r.track_name
        if name in artist_node.children:
            name = f"{name} #{i}"
        artist_node.add_child(TreeNode(name, "track", count=int(r.popularity), extra=int(r.year)))


def tree_lines(node, limits, prefix="", level=0):
    kids = sorted(node.children.values(), key=lambda c: (-c.count, c.name))
    lim = limits[level] if level < len(limits) and limits[level] is not None else len(kids)
    shown, hidden = kids[:lim], max(0, len(kids) - lim)
    out = []
    for i, kid in enumerate(shown):
        last = i == len(shown) - 1 and hidden == 0
        out.append(f"{prefix}{'└── ' if last else '├── '}{kid.label()}")
        out += tree_lines(kid, limits, prefix + ("    " if last else "│   "), level + 1)
    if hidden:
        out.append(f"{prefix}└── … (+{hidden:,} lainnya)")
    return out


def _esc(s, n=34):
    s = str(s).replace('"', "'").replace("\\", "/")
    return s if len(s) <= n else s[: n - 1] + "…"


def tree_to_dot(root, limits):
    colors = {"root": "#D2F26A", "genre": "#DDAAFF", "artist": "#F29CB7", "track": "#FBCF4F"}
    lines = [
        "digraph G {",
        "rankdir=LR;",
        'bgcolor="transparent";',
        'node [shape=box, style="rounded,filled", fontname="Helvetica", fontsize=11, color="#522A6F", fontcolor="#1b1320"];',
        'edge [color="#DDAAFF", penwidth=1.3];',
    ]
    counter = [0]

    def walk(node, level):
        nid = f"n{counter[0]}"
        counter[0] += 1
        lines.append(f'{nid} [label="{_esc(node.label(emoji=False))}", fillcolor="{colors[node.kind]}"];')
        kids = sorted(node.children.values(), key=lambda c: (-c.count, c.name))
        lim = limits[level] if level < len(limits) and limits[level] is not None else len(kids)
        for kid in kids[:lim]:
            lines.append(f"{nid} -> {walk(kid, level + 1)};")
        return nid

    walk(root, 0)
    lines.append("}")
    return "\n".join(lines)


class BSTNode:
    __slots__ = ("key", "vals", "left", "right")

    def __init__(self, key, val):
        self.key, self.vals, self.left, self.right = key, [val], None, None


class BST:
    """Binary Search Tree (iteratif, tanpa rekursi agar aman untuk data besar)."""

    def __init__(self):
        self.root, self.size = None, 0

    def insert(self, key, val):
        if self.root is None:
            self.root, self.size = BSTNode(key, val), 1
            return
        cur = self.root
        while True:
            if key == cur.key:
                cur.vals.append(val)
                return
            if key < cur.key:
                if cur.left is None:
                    cur.left, self.size = BSTNode(key, val), self.size + 1
                    return
                cur = cur.left
            else:
                if cur.right is None:
                    cur.right, self.size = BSTNode(key, val), self.size + 1
                    return
                cur = cur.right

    def search(self, key):
        """Return (daftar_nilai | None, jumlah_perbandingan, jalur_kunci)."""
        cur, comps, path = self.root, 0, []
        while cur is not None:
            comps += 1
            path.append(cur.key)
            if key == cur.key:
                return cur.vals, comps, path
            cur = cur.left if key < cur.key else cur.right
        return None, comps, path

    def height(self):
        if self.root is None:
            return 0
        h, stack = 0, [(self.root, 1)]
        while stack:
            node, d = stack.pop()
            h = max(h, d)
            if node.left:
                stack.append((node.left, d + 1))
            if node.right:
                stack.append((node.right, d + 1))
        return h

    def inorder(self, limit=20):
        out, stack, cur = [], [], self.root
        while (cur is not None or stack) and len(out) < limit:
            while cur is not None:
                stack.append(cur)
                cur = cur.left
            cur = stack.pop()
            out.append(cur.key)
            cur = cur.right
        return out

    def to_dot(self, n=18):
        lines = [
            "digraph BST {",
            'bgcolor="transparent";',
            'node [shape=ellipse, style=filled, fillcolor="#DDAAFF", color="#522A6F", fontcolor="#1b1320", fontname="Helvetica", fontsize=11];',
            'edge [color="#F29CB7", fontcolor="#FAEADD", penwidth=1.3];',
        ]
        if self.root is None:
            return "digraph BST {}"
        stack, cnt = [(self.root, "n0")], 1
        while stack:
            node, nid = stack.pop()
            lines.append(f'{nid} [label="{_esc(node.key, n)}"];')
            for side, child in (("L", node.left), ("R", node.right)):
                if child:
                    cid = f"n{cnt}"
                    cnt += 1
                    lines.append(f'{nid} -> {cid} [label="{side}", fontsize=9];')
                    stack.append((child, cid))
        lines.append("}")
        return "\n".join(lines)


# =====================================================================
# 5. HALAMAN
# =====================================================================
def show_table(df, max_height=520):
    """Tabel bertema Dusk Gradient (HTML + CSS).
    Pengganti st.dataframe, karena st.dataframe digambar di canvas sehingga warnanya tidak bisa diubah lewat CSS."""
    if df is None or len(df) == 0:
        st.info("Tidak ada data.")
        return
    cols = list(df.columns)
    idx = df.index
    if isinstance(idx, pd.RangeIndex) and idx.start == 0:
        row_ids = [i + 1 for i in idx]  # nomor urut mulai dari 1
    else:
        row_ids = list(idx)
    num_cols = {c for c in cols
                if pd.api.types.is_numeric_dtype(df[c]) and not pd.api.types.is_bool_dtype(df[c])}

    def fmt(col, v):
        if v is None or (not isinstance(v, str) and pd.isna(v)):
            return "—"
        if isinstance(v, (bool, np.bool_)):
            return "✅" if v else "❌"
        if isinstance(v, (int, np.integer)):
            return str(int(v)) if col == "year" else f"{int(v):,}"
        if isinstance(v, (float, np.floating)):
            return f"{float(v):,.3f}".rstrip("0").rstrip(".")
        return html_lib.escape(str(v)).replace("$", "&#36;")

    def cell(col, v):
        text = fmt(col, v)
        if col == "genre":
            return f'<td><span class="dz-pill dz-genre">{text}</span></td>'
        if col == "popularity":
            return f'<td class="dz-num"><span class="dz-pill dz-pop">{text}</span></td>'
        cls = ' class="dz-num"' if col in num_cols else ""
        return f"<td{cls}>{text}</td>"

    head = ['<th class="dz-idx">#</th>']
    for c in cols:
        cls = ' class="dz-num"' if c in num_cols else ""
        head.append(f"<th{cls}>{html_lib.escape(str(c).replace('_', ' '))}</th>")

    body = []
    for rid, row in zip(row_ids, df.itertuples(index=False, name=None)):
        tds = "".join(cell(c, v) for c, v in zip(cols, row))
        body.append(f'<tr><td class="dz-idx">{html_lib.escape(str(rid))}</td>{tds}</tr>')

    table = (
        f'<div class="dz-wrap" style="max-height:{int(max_height)}px">'
        f'<table class="dz-table"><thead><tr>{"".join(head)}</tr></thead>'
        f'<tbody>{"".join(body)}</tbody></table></div>'
    )
    st.markdown(table, unsafe_allow_html=True)


def show_rows(ds, idx_list, max_rows=500):
    if not idx_list:
        st.info("Tidak ada data yang cocok.")
        return
    shown = idx_list[:max_rows]
    show_table(ds.df.iloc[shown][DISPLAY_COLS].reset_index(drop=True))
    if len(idx_list) > max_rows:
        st.caption(f"Menampilkan {max_rows:,} dari {len(idx_list):,} hasil.")


# ---------------------------- HOME ----------------------------------
def page_home(ds: Dataset):
    st.title("🎵 Spotify Data Explorer")
    chips = "".join(f'<span class="team-chip c{i % 5}">{html_lib.escape(n)}</span>' for i, n in enumerate(TEAM))
    st.markdown(f'<div class="team"><em class="team-label">Dibuat oleh</em>{chips}</div>', unsafe_allow_html=True)

    df = ds.df
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Lagu", f"{ds.n:,}")
    c2.metric("Total Artis", f"{df['artist_name'].nunique():,}")
    c3.metric("Total Genre", f"{df['genre'].nunique():,}")
    c4.metric("Rentang Tahun", f"{int(df['year'].min())} – {int(df['year'].max())}")

    st.subheader("Distribusi Lagu Berdasarkan Tahun Rilis")
    fig = px.bar(ds.year_counts, x="year", y="jumlah", labels={"year": "Tahun", "jumlah": "Jumlah lagu"})
    st.plotly_chart(fig)

    left, right = st.columns(2)
    top_n = st.slider("Jumlah Top-N", 5, 30, 10)
    with left:
        st.subheader(f"Top {top_n} Artis (Jumlah Lagu Terbanyak)")
        top_art = ds.artist_counts.head(top_n).rename("jumlah_lagu").reset_index()
        top_art.columns = ["artis", "jumlah_lagu"]
        fig = px.bar(top_art.iloc[::-1], x="jumlah_lagu", y="artis", orientation="h")
        st.plotly_chart(fig)
    with right:
        st.subheader(f"Top {top_n} Lagu Terpopuler")
        top_songs = df.nlargest(top_n, "popularity")[DISPLAY_COLS].reset_index(drop=True)
        top_songs.index += 1
        show_table(top_songs)

    st.subheader("Rata-rata Popularity per Genre")
    gs = ds.genre_stats.sort_values("rata_rata", ascending=False)
    fig = px.bar(gs, x="genre", y="rata_rata", hover_data=["jumlah_lagu"],
                 labels={"rata_rata": "Rata-rata popularity", "genre": "Genre"}, height=450)
    st.plotly_chart(fig)

    # ------------------- Eksplorasi Visualisasi -------------------
    st.subheader("Eksplorasi Visualisasi")
    v1, v2, v3, v4, v5, v6 = st.tabs([
        "Proporsi Genre (Donut)", "Tren Popularitas (Garis)", "Sebaran Popularitas (Histogram)",
        "Jumlah vs Popularitas (Bubble)", "Genre × Tahun (Heatmap)", "Popularitas per Genre (Box Plot)",
    ])
    gs_all = ds.genre_stats.assign(genre=ds.genre_stats["genre"].astype(str))

    with v1:
        n_top = st.slider("Jumlah genre ditampilkan", 5, 15, 10, key="viz_pie_n")
        ranked = gs_all.sort_values("jumlah_lagu", ascending=False)
        rest = int(ranked["jumlah_lagu"].iloc[n_top:].sum())
        pie_df = pd.concat(
            [ranked[["genre", "jumlah_lagu"]].head(n_top),
             pd.DataFrame({"genre": ["Lainnya"], "jumlah_lagu": [rest]})],
            ignore_index=True,
        )
        fig = px.pie(pie_df, names="genre", values="jumlah_lagu", hole=0.55, color_discrete_sequence=PIE_COLORS)
        fig.update_traces(textinfo="percent+label", textposition="outside",
                          marker=dict(line=dict(color=CHAR, width=2)))
        fig.update_layout(showlegend=False, height=540, margin=dict(t=40, b=40, l=80, r=80))
        st.plotly_chart(fig)

    with v2:
        fig = px.line(ds.year_pop, x="year", y="rata_rata", markers=True,
                      labels={"year": "Tahun", "rata_rata": "Rata-rata popularity"})
        fig.update_traces(line=dict(color=LAV, width=3), marker=dict(color=SUN, size=9))
        fig.update_layout(height=460)
        st.plotly_chart(fig)

    with v3:
        fig = px.bar(ds.pop_hist, x="popularity", y="jumlah",
                     labels={"popularity": "Nilai popularity", "jumlah": "Jumlah lagu"})
        fig.update_traces(marker_color=ROSE)
        fig.update_layout(bargap=0.05, height=460)
        st.plotly_chart(fig)

    with v4:
        b = gs_all.copy()
        b["label"] = ""
        top_ix = b.nlargest(10, "jumlah_lagu").index
        b.loc[top_ix, "label"] = b.loc[top_ix, "genre"]
        fig = px.scatter(b, x="jumlah_lagu", y="rata_rata", size="jumlah_lagu", color="rata_rata",
                         text="label", hover_name="genre", log_x=True, size_max=48,
                         color_continuous_scale=SCALE,
                         labels={"jumlah_lagu": "Jumlah lagu (skala log)", "rata_rata": "Rata-rata popularity"})
        fig.update_traces(textposition="top center", textfont_color=CREAM)
        fig.update_layout(coloraxis_showscale=False, height=540)
        st.plotly_chart(fig)

    with v5:
        fig = px.imshow(ds.heat, aspect="auto", color_continuous_scale=SCALE,
                        labels=dict(x="Tahun", y="Genre", color="Jumlah lagu"))
        fig.update_xaxes(type="category")
        fig.update_layout(height=520)
        st.plotly_chart(fig)

    with v6:
        top_box = gs_all.nlargest(10, "jumlah_lagu")["genre"].tolist()
        sm = ds.sample.assign(genre=ds.sample["genre"].astype(str))
        sm = sm[sm["genre"].isin(top_box)]
        fig = px.box(sm, x="genre", y="popularity", color="genre", points=False,
                     category_orders={"genre": top_box}, color_discrete_sequence=PIE_COLORS,
                     labels={"genre": "Genre", "popularity": "Popularity"})
        fig.update_layout(showlegend=False, height=520)
        st.plotly_chart(fig)


# ---------------------------- SEARCH --------------------------------
def text_search_ui(ds, field):
    label = "judul lagu" if field == "track" else "nama artis"
    items = ds.tracks_l if field == "track" else ds.artists_l
    q = st.text_input(f"Masukkan {label}", key=f"q_{field}")
    c1, c2 = st.columns(2)
    exact = c1.checkbox("Cocok persis (exact match)", key=f"ex_{field}")
    stop = c2.checkbox("Berhenti di kecocokan pertama", key=f"st_{field}")
    if not q.strip():
        st.info(f"Masukkan {label}")
        return
    idx, comps, dt = linear_search(items, q.strip().lower(), exact, stop)
    m1, m2, m3 = st.columns(3)
    m1.metric("Hasil ditemukan", f"{len(idx):,}")
    m2.metric("Jumlah perbandingan", f"{comps:,}")
    m3.metric("Waktu eksekusi", ms(dt))
    show_rows(ds, idx)


def page_search(ds: Dataset):
    st.title("🔎 Music Search")
    t1, t2, t3 = st.tabs(["Judul Lagu", "Nama Artis", "Filter Genre & Tahun"])
    with t1:
        text_search_ui(ds, "track")
    with t2:
        text_search_ui(ds, "artist")
    with t3:
        st.write("Searching kombinasi: genre + rentang tahun + popularitas minimum dalam satu kali scan.")
        c1, c2, c3 = st.columns(3)
        genre = c1.selectbox("Genre", ["(Semua)"] + ds.genre_list)
        y_lo, y_hi = int(ds.df["year"].min()), int(ds.df["year"].max())
        yr = c2.slider("Rentang tahun", y_lo, y_hi, (y_lo, y_hi))
        min_pop = c3.slider("Popularity minimum", 0, 100, 0)
        if st.button("Cari", key="btn_combined"):
            idx, comps, dt = combined_search(ds, None if genre == "(Semua)" else genre, yr[0], yr[1], min_pop)
            m1, m2, m3 = st.columns(3)
            m1.metric("Hasil ditemukan", f"{len(idx):,}")
            m2.metric("Jumlah perbandingan", f"{comps:,}")
            m3.metric("Waktu eksekusi", ms(dt))
            show_rows(ds, idx)


# ---------------------------- SORTING -------------------------------
def page_sorting(ds: Dataset):
    st.title("📊 Music Sorting")
    t1, t2, t3, t4, t5 = st.tabs([
        "Lagu Terpopuler (Bubble)", "Artis Terbanyak (Selection)",
        "Urutan Tahun (Insertion)", "Pengurutan Popularitas (Merge)", "Perbandingan Waktu",
    ])
    df = ds.df

    # --- Bubble Sort: ranking lagu terpopuler ---
    with t1:
        st.write(
            "**Bubble Sort Top-K**: Bubble Sort dijalankan pada seluruh data (sesuai filter) selama K putaran. "
            "Setiap putaran 'menggelembungkan' satu lagu paling populer ke posisi depan, "
            "jadi K posisi teratas sama persis dengan hasil Bubble Sort penuh."
        )
        c1, c2 = st.columns(2)
        g = c1.selectbox("Filter genre (opsional, makin sempit makin cepat)", ["(Semua)"] + ds.genre_list, key="bub_g")
        k = c2.slider("K (jumlah ranking)", 5, 50, 10, key="bub_k")
        if st.button("Jalankan Bubble Sort", key="bub_run"):
            with st.spinner("Menjalankan Bubble Sort..."):
                if g == "(Semua)":
                    idxs = np.arange(ds.n)
                else:
                    idxs = np.flatnonzero((df["genre"] == g).to_numpy())
                keys = make_keys(df["popularity"].to_numpy()[idxs], idxs, descending=True)
                out, comps, dt = timed(bubble_sort, keys, k)
            m1, m2, m3 = st.columns(3)
            m1.metric("Jumlah data diproses", f"{len(keys):,}")
            m2.metric("Jumlah perbandingan", f"{comps:,}")
            m3.metric("Waktu eksekusi", ms(dt))
            res = df.iloc[decode_idx(out[:k])][DISPLAY_COLS].reset_index(drop=True)
            res.index += 1
            show_table(res)

    # --- Selection Sort: ranking artis ---
    with t2:
        st.write(
            "**Selection Sort Top-K** pada jumlah lagu seluruh artis. Urutan artis diacak dulu agar tidak "
            "bergantung pada urutan bawaan pandas."
        )
        k = st.slider("K (jumlah ranking)", 5, 50, 10, key="sel_k")
        if st.button("Jalankan Selection Sort", key="sel_run"):
            names = ds.artist_counts.index.to_numpy()
            counts = ds.artist_counts.to_numpy()
            perm = np.random.default_rng(7).permutation(len(names))
            names, counts = names[perm], counts[perm]
            keys = make_keys(counts, np.arange(len(names)), descending=True)
            out, comps, dt = timed(selection_sort, keys, k)
            m1, m2, m3 = st.columns(3)
            m1.metric("Jumlah artis diproses", f"{len(keys):,}")
            m2.metric("Jumlah perbandingan", f"{comps:,}")
            m3.metric("Waktu eksekusi", ms(dt))
            ids = decode_idx(out[:k])
            res = pd.DataFrame({"artis": names[ids], "jumlah_lagu": counts[ids]})
            res.index += 1
            show_table(res)

    # --- Insertion Sort: urutan tahun ---
    with t3:
        st.write("**Insertion Sort** mengurutkan sampel acak lagu berdasarkan tahun rilis (lama → baru).")
        n = st.slider("Ukuran sampel", 500, 5000, 2000, 500, key="ins_n")
        if n >= 4000:
            st.warning("Insertion Sort O(n²): ukuran besar bisa memakan beberapa detik.")
        if st.button("Jalankan Insertion Sort", key="ins_run"):
            idxs = sample_idx(ds.n, n)
            keys = make_keys(df["year"].to_numpy()[idxs], idxs, descending=False)
            out, comps, dt = timed(insertion_sort, keys)
            m1, m2, m3 = st.columns(3)
            m1.metric("Jumlah data", f"{len(keys):,}")
            m2.metric("Jumlah perbandingan", f"{comps:,}")
            m3.metric("Waktu eksekusi", ms(dt))
            res = df.iloc[decode_idx(out)][DISPLAY_COLS].reset_index(drop=True)
            show_table(res.head(200))
            st.caption("Menampilkan 200 baris pertama hasil pengurutan.")

    # --- Merge Sort: popularitas ---
    with t4:
        st.write("**Merge Sort** mengurutkan lagu berdasarkan popularitas (tinggi → rendah).")
        c1, c2 = st.columns(2)
        whole = c2.checkbox("Gunakan seluruh dataset (bisa >15 detik)", key="mer_all")
        n = c1.slider("Ukuran sampel", 10_000, min(500_000, ds.n), min(100_000, ds.n), 10_000, key="mer_n",
                      disabled=whole)
        if st.button("Jalankan Merge Sort", key="mer_run"):
            with st.spinner("Menjalankan Merge Sort..."):
                idxs = np.arange(ds.n) if whole else sample_idx(ds.n, n)
                keys = make_keys(df["popularity"].to_numpy()[idxs], idxs, descending=True)
                out, comps, dt = timed(merge_sort, keys)
            m1, m2, m3 = st.columns(3)
            m1.metric("Jumlah data", f"{len(keys):,}")
            m2.metric("Jumlah perbandingan", f"{comps:,}")
            m3.metric("Waktu eksekusi", ms(dt))
            res = df.iloc[decode_idx(out[:50])][DISPLAY_COLS].reset_index(drop=True)
            res.index += 1
            show_table(res)
            st.caption("Menampilkan 50 lagu terpopuler dari data yang diurutkan.")

    # --- Perbandingan waktu ---
    with t5:
        st.write("Semua algoritma mengurutkan **data yang sama** (sampel acak popularitas).")
        n = st.slider("Ukuran sampel", 500, 5000, 2000, 500, key="cmp_n")
        log_y = st.checkbox("Skala logaritmik (sumbu Y)", value=True, key="cmp_log")
        if st.button("Bandingkan Algoritma", key="cmp_run"):
            idxs = sample_idx(ds.n, n)
            keys = make_keys(df["popularity"].to_numpy()[idxs], idxs, descending=True)
            reference = sorted(keys)
            rows = []
            prog = st.progress(0.0)
            for i, (name, fn) in enumerate(ALGOS.items()):
                out, comps, dt = timed(fn, keys)
                rows.append({
                    "Algoritma": name, "Waktu (ms)": round(dt * 1000, 3),
                    "Perbandingan": comps if comps else None,
                    "Kompleksitas": COMPLEXITY[name], "Hasil benar": out == reference,
                })
                prog.progress((i + 1) / len(ALGOS))
            prog.empty()
            res = pd.DataFrame(rows).sort_values("Waktu (ms)").reset_index(drop=True)
            show_table(res)
            fig = px.bar(res, x="Algoritma", y="Waktu (ms)", color="Algoritma", log_y=log_y,
                         text="Waktu (ms)", title=f"Waktu eksekusi untuk n = {len(keys):,}")
            st.plotly_chart(fig)
            st.caption("Python sorted() ditulis dalam C sehingga jauh lebih cepat; dimasukkan hanya sebagai pembanding.")


# ---------------------------- TREE ----------------------------------
def page_tree(ds: Dataset):
    st.title("🌳 Music Tree")
    if ds.tree is None:
        with st.spinner("Membangun tree Genre → Artis (sekali saja)..."):
            ds.tree = build_genre_artist_tree(ds.df)
    tree = ds.tree
    n_art = sum(len(gn.children) for gn in tree.children.values())

    t1, t2 = st.tabs(["Hierarchical Tree: Genre → Artis → Lagu", "Binary Search Tree (BST)"])

    with t1:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Root", tree.name)
        c2.metric("Node genre", f"{len(tree.children):,}")
        c3.metric("Node artis", f"{n_art:,}")
        c4.metric("Tinggi tree", "3 level (+ root)")

        genre = st.selectbox("Pilih genre", ds.genre_list, index=ds.genre_list.index("pop") if "pop" in ds.genre_list else 0)
        c1, c2 = st.columns(2)
        n_artists = c1.slider("Jumlah artis ditampilkan (terbanyak lagu)", 3, 15, 5)
        n_songs = c2.slider("Jumlah lagu per artis (terpopuler)", 1, 8, 3)

        gnode = tree.children[genre]
        gdf = ds.df[ds.df["genre"] == genre]
        top_artists = sorted(gnode.children.values(), key=lambda a: (-a.count, a.name))[:n_artists]
        for a in top_artists:
            rows = gdf[gdf["artist_name"] == a.name].sort_values("popularity", ascending=False)
            attach_songs(a, rows)

        limits = (None, n_artists, n_songs)
        sub_root = TreeNode("Spotify", "root", count=tree.count)
        sub_root.add_child(gnode)
        tt1, tt2, tt3 = st.tabs(["Teks", "Diagram (Graphviz)", "Treemap Seluruh Genre"])
        with tt1:
            st.code("\n".join([sub_root.label()] + tree_lines(sub_root, limits)), language=None)
        with tt2:
            st.graphviz_chart(tree_to_dot(sub_root, limits))
        with tt3:
            data = []
            for gn in tree.children.values():
                for a in sorted(gn.children.values(), key=lambda x: -x.count)[:5]:
                    data.append({"genre": gn.name, "artis": a.name, "lagu": a.count})
            fig = px.treemap(pd.DataFrame(data), path=["genre", "artis"], values="lagu", height=650)
            st.plotly_chart(fig)
            st.caption("Pengelompokan genre: ukuran kotak = jumlah lagu (5 artis teratas per genre).")

    with t2:
        st.write("BST dibangun dari **judul lagu** (huruf kecil) pada sampel acak. Kunci lebih kecil ke kiri, lebih besar ke kanan.")
        c1, c2 = st.columns([3, 1])
        n = c1.slider("Jumlah lagu pada BST", 100, 50_000, 5_000, 100, key="bst_n")
        if c2.button("Bangun BST", key="bst_build"):
            idxs = sample_idx(ds.n, n, seed=random.randint(0, 10_000))
            t0 = time.perf_counter()
            bst = BST()
            for i in idxs:
                bst.insert(ds.tracks_l[i], int(i))
            st.session_state["bst"] = bst
            st.session_state["bst_build_time"] = time.perf_counter() - t0

        bst = st.session_state.get("bst")
        if bst is None:
            st.info("Klik **Bangun BST** untuk membuat tree.")
        else:
            h = bst.height()
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Jumlah node", f"{bst.size:,}")
            m2.metric("Tinggi BST", h)
            m3.metric("Tinggi ideal", math.ceil(math.log2(bst.size + 1)))
            m4.metric("Waktu bangun", ms(st.session_state["bst_build_time"]))
            st.write("**In-order traversal (20 pertama, otomatis terurut alfabet):**")
            st.code(" | ".join(bst.inorder(20)), language=None)

            q = st.text_input("Cari judul lagu di BST (persis, tidak peka huruf besar/kecil)", key="bst_q")
            if q.strip():
                vals, comps, path = bst.search(q.strip().lower())
                m1, m2 = st.columns(2)
                m1.metric("Jumlah perbandingan", comps)
                m2.metric("Status", "Ditemukan" if vals else "Tidak ditemukan")
                st.caption("Jalur node yang dikunjungi: " + " → ".join(_esc(p, 25) for p in path[:12]) + (" …" if len(path) > 12 else ""))
                if vals:
                    show_rows(ds, vals)

        st.markdown("---")
        st.subheader("Visualisasi BST kecil")
        k = st.slider("Jumlah node", 5, 20, 10, key="bst_demo_k")
        if st.button("Buat contoh BST", key="bst_demo_btn") or "bst_demo" not in st.session_state:
            demo = BST()
            for i in sample_idx(ds.n, k, seed=random.randint(0, 10_000)):
                demo.insert(ds.df["track_name"].iat[int(i)][:20], int(i))
            st.session_state["bst_demo"] = demo
        st.graphviz_chart(st.session_state["bst_demo"].to_dot())


# =====================================================================
# 6. MAIN
# =====================================================================
PAGES = {
    "🏠 Home": page_home,
    "🔎 Music Search": page_search,
    "📊 Music Sorting": page_sorting,
    "🌳 Music Tree": page_tree,
}


def main():
    st.sidebar.title("🎵 Spotify Explorer")
    page = st.sidebar.radio("Navigasi", list(PAGES))
    found = find_csv_files(DEFAULT_CSV)
    if not found:
        try:
            found = list(download_from_github(GITHUB_REPO, GITHUB_BRANCH))
        except Exception as e:
            local_csv = [os.path.relpath(f, _app_dir()) for f in _walk_files(_app_dir(), (".csv", ".csv.gz"))]
            st.error("Data Spotify tidak ditemukan.")
            st.markdown(
                f"- **Folder app** (`{_app_dir()}`): file CSV yang terlihat → `{local_csv or 'tidak ada'}`\n"
                f"- **GitHub** (`{GITHUB_REPO}`, branch `{GITHUB_BRANCH}`): {type(e).__name__}: {e}\n\n"
                "Artinya file `spotify_data_part_1.csv.gz` & `spotify_data_part_2.csv.gz` belum ada di repo GitHub "
                "(cek halaman repo di browser). Jalankan ulang notebook upload sampai sel verifikasi menampilkan ✅."
            )
            st.stop()
    ds = get_dataset(paths=tuple(found))

    PAGES[page](ds)


main()
