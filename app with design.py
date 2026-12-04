# -*- coding: utf-8 -*-
"""
SPOTIFY DATA EXPLORER - Streamlit Web App
=========================================
Fitur : Statistik, Searching (Linear Search), Sorting (Bubble/Selection/
        Insertion/Merge/Quick), Tree (Genre -> Artis -> Lagu) dan BST.

Cara menjalankan:
    pip install streamlit pandas numpy plotly
    streamlit run app.py

Letakkan file `spotify_data.csv` di folder yang sama dengan app.py
Salin juga `config.toml` ke folder `.streamlit/` (di sebelah app.py) agar
slider, checkbox, dan widget bawaan Streamlit ikut berwarna hijau sage.
"""

import glob
import html as _html
import io
import json
import math
import os
import random
import re
import tempfile
import time
import urllib.parse
import urllib.request

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

st.set_page_config(page_title="Spotify Data Explorer", page_icon="🎵", layout="wide",
                   initial_sidebar_state="collapsed")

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


# =====================================================================
# 0. TEMA TAMPILAN: krem + hijau sage (gaya "playlist" dengan piringan hitam)
# =====================================================================
BG, CREAM, CARD = "#efecd9", "#f7f5e6", "#909874"
SAGE, SAGE_D, OLIVE, INK, WHITE = "#a3aa83", "#8d9572", "#5f6647", "#3f4430", "#fffdf2"
FONT = "Montserrat, 'Segoe UI', Arial, sans-serif"
GRID = "rgba(95,102,71,0.16)"

pio.templates["sage"] = go.layout.Template(layout=go.Layout(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(247,245,230,0.65)",
    font=dict(color=INK, family=FONT),
    colorway=["#8d9572", "#5f6647", "#b59f6b", "#a8776a", "#6f8a8f", "#7d6f8f", "#a3aa83", "#8a7a52"],
    xaxis=dict(gridcolor=GRID, linecolor=SAGE, zerolinecolor=GRID, tickfont=dict(color=INK)),
    yaxis=dict(gridcolor=GRID, linecolor=SAGE, zerolinecolor=GRID, tickfont=dict(color=INK)),
    title=dict(font=dict(family=FONT, color=OLIVE, size=17)),
    legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color=INK)),
    hoverlabel=dict(bgcolor=SAGE_D, font=dict(color=WHITE, family=FONT)),
))
pio.templates.default = "sage"
px.defaults.template = "sage"

# bunga magnolia dekoratif (SVG -> data URI, dipakai di hero & footer)
_FLOWER_SVG = (
    "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 200 200'>"
    "<g fill='#f4f4f0' stroke='#6f6f69' stroke-width='1.4'>"
    + "".join(f"<ellipse cx='100' cy='58' rx='22' ry='46' transform='rotate({a} 100 100)'/>"
              for a in (0, 60, 120, 180, 240, 300))
    + "</g><g fill='#e3e3dc' stroke='#6f6f69' stroke-width='1.2'>"
    + "".join(f"<ellipse cx='100' cy='72' rx='16' ry='32' transform='rotate({a} 100 100)'/>"
              for a in (30, 90, 150, 210, 270, 330))
    + "</g><circle cx='100' cy='100' r='9' fill='#b8aa7a'/></svg>"
)
FLOWER_URI = "data:image/svg+xml;utf8," + urllib.parse.quote(_FLOWER_SVG)

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@500;600;700;800;900&display=swap');
:root{--bg:#efecd9;--cream:#f7f5e6;--card:#909874;--sage:#a3aa83;--sage-d:#8d9572;--olive:#5f6647;--ink:#3f4430;--white:#fffdf2;}

/* ---------- dasar ---------- */
.stApp{background:radial-gradient(900px 420px at 100% 0%,rgba(163,170,131,.22),transparent 65%),var(--bg);color:var(--ink);}
.stApp,.stApp p,.stApp li,.stApp label,.stApp button,.stApp input,.stApp textarea,.stApp h1,.stApp h2,.stApp h3,.stApp h4,
[data-testid="stMetricValue"],[data-testid="stMetricLabel"],[data-baseweb="tab"],[data-baseweb="select"] div,
[data-testid="stSliderThumbValue"],[data-testid="stTickBarMin"],[data-testid="stTickBarMax"],[data-testid="stCaptionContainer"]{
  font-family:'Montserrat','Segoe UI',Arial,sans-serif;}
.stMarkdown p,.stMarkdown li,label,.stApp label p{color:var(--ink);}
[data-testid="stCaptionContainer"],[data-testid="stCaptionContainer"] p{color:#7d8564 !important;}
[data-testid="stHeader"]{background:transparent;}
[data-testid="stSidebar"],[data-testid="stSidebarCollapsedControl"],[data-testid="collapsedControl"]{display:none !important;}
#MainMenu,footer{visibility:hidden;}
.block-container{max-width:1180px;padding-top:1.6rem;}
hr{border-color:rgba(141,149,114,.45) !important;}
h1,h2,h3,h4{font-weight:900 !important;text-transform:uppercase;letter-spacing:.04em;color:var(--sage-d) !important;}
[data-testid="stHeading"] h2,[data-testid="stHeading"] h3{font-size:1.3rem !important;border-bottom:3px solid var(--sage-d);display:inline-block;padding-bottom:.18rem;}

/* ---------- navigasi atas (radio horizontal) ---------- */
[data-testid="stRadio"] [role="radiogroup"]{gap:.4rem 1.7rem;flex-wrap:wrap;}
[data-testid="stRadio"] label{margin:0;padding:.35rem 0;cursor:pointer;border-bottom:3px solid transparent;}
[data-testid="stRadio"] label[data-baseweb="radio"]>div:first-child{display:none;}
[data-testid="stRadio"] label p{font-weight:800;font-size:.84rem;letter-spacing:.07em;text-transform:uppercase;color:var(--sage-d);}
[data-testid="stRadio"] label:hover p{color:var(--olive);}
[data-testid="stRadio"] label:has(input:checked){border-bottom-color:var(--olive);}
[data-testid="stRadio"] label:has(input:checked) p{color:var(--olive);}

.brand{display:flex;align-items:center;justify-content:flex-end;gap:14px;}
.brand-text{text-align:right;font-weight:800;font-size:.78rem;letter-spacing:.06em;line-height:1.25;color:var(--sage-d);text-transform:uppercase;}
.brand-text small{display:block;font-weight:700;font-size:.66rem;color:#7d8564;}

/* ---------- piringan hitam ---------- */
.disc{position:relative;border-radius:50%;background:repeating-radial-gradient(circle at 50% 50%,#0c0c0c 0 2px,#1d1d1d 2px 3.5px);}
.disc::before{content:"";position:absolute;inset:0;border-radius:50%;
  background:conic-gradient(from 25deg,transparent 0 18%,rgba(255,255,255,.16) 24%,transparent 30% 68%,rgba(255,255,255,.12) 74%,transparent 80%);}
.disc::after{content:"";position:absolute;left:50%;top:50%;width:36%;height:36%;transform:translate(-50%,-50%);border-radius:50%;
  background:radial-gradient(circle,#efecd9 0 4%,#a3aa83 5% 62%,#8d9572 63% 100%);box-shadow:0 0 0 3px rgba(255,255,255,.1);}
.avatar{width:62px;height:62px;border:3px solid var(--sage-d);box-shadow:0 4px 12px rgba(63,68,48,.3);}

/* ---------- hero ---------- */
.hero{position:relative;overflow:hidden;min-height:290px;padding:34px 40px 34px 290px;margin:14px 0 30px;display:flex;align-items:center;}
.vinyl{position:absolute;left:-130px;top:50%;width:350px;height:350px;margin-top:-175px;box-shadow:0 12px 30px rgba(40,44,30,.35);animation:spin 22s linear infinite;}
@keyframes spin{to{transform:rotate(360deg);}}
.ring{position:absolute;left:-165px;top:50%;width:430px;height:430px;margin-top:-215px;border-radius:50%;border:8px solid #c6caac;
  border-left-color:transparent;border-bottom-color:transparent;transform:rotate(-35deg);}
.ctls{position:absolute;left:20px;bottom:18px;display:flex;gap:10px;z-index:2;}
.ctls span{width:44px;height:44px;border-radius:12px;background:var(--sage-d);color:var(--white);display:flex;align-items:center;justify-content:center;
  font-size:1.05rem;box-shadow:0 4px 0 rgba(95,102,71,.3);}
.flower{position:absolute;right:-14px;bottom:-34px;width:190px;height:190px;background:url("__FLOWER__") center/contain no-repeat;opacity:.92;pointer-events:none;}
.hero-body{position:relative;z-index:1;max-width:640px;}
.hero-title{font-weight:900;font-size:3rem;line-height:1.05;text-transform:uppercase;letter-spacing:.02em;color:var(--sage-d);}
.hero-line{height:4px;width:100%;max-width:420px;background:var(--sage-d);border-radius:4px;margin:.55rem 0 .9rem;}
.hero-sub{font-weight:700;font-size:.82rem;letter-spacing:.14em;text-transform:uppercase;color:#7d8564;}
.pill{display:inline-flex;align-items:center;gap:10px;margin-top:1.3rem;padding:8px 10px 8px 16px;border-radius:999px;background:var(--sage);box-shadow:0 4px 0 rgba(95,102,71,.25);}
.pill-ic{color:var(--white);font-weight:900;}
.pill-in{background:var(--cream);color:var(--sage-d);border-radius:999px;padding:6px 18px;font-weight:800;font-size:.8rem;letter-spacing:.05em;text-transform:uppercase;}
.team{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px 10px;margin-top:1.3rem;max-width:700px;}
.team-m{display:flex;flex-direction:column;background:var(--card);border-radius:16px;padding:8px 16px;box-shadow:0 3px 0 rgba(95,102,71,.28);}
.team-m b{color:var(--white);font-weight:800;font-size:.78rem;text-transform:uppercase;letter-spacing:.03em;line-height:1.25;}
.team-m span{color:#e6e9d3;font-weight:600;font-size:.68rem;letter-spacing:.08em;}
@media(max-width:900px){.team{grid-template-columns:1fr;}}
@media(max-width:900px){.vinyl,.ring,.ctls{display:none;}.hero{padding:22px 10px;min-height:0;}.hero-title{font-size:2.1rem;}.flower{width:110px;height:110px;}}

/* ---------- kartu metrik ---------- */
[data-testid="stMetric"]{background:var(--card);border-radius:24px;padding:16px 20px;
  box-shadow:0 5px 0 rgba(95,102,71,.28),inset 0 0 0 3px rgba(255,255,255,.12);}
[data-testid="stMetricLabel"] p{color:#eef0dc !important;text-transform:uppercase;letter-spacing:.08em;font-size:.72rem;font-weight:700;}
[data-testid="stMetricValue"],[data-testid="stMetricValue"] div{color:var(--white) !important;font-weight:800;}

/* ---------- kartu playlist ---------- */
.pl{display:flex;align-items:center;gap:22px;margin:0 0 14px;}
.pl-card{flex:1.7;display:flex;align-items:center;gap:16px;background:var(--card);border-radius:24px;padding:12px 20px;color:var(--white);
  box-shadow:0 5px 0 rgba(95,102,71,.28);}
.pl-card.sel{outline:3px solid #b7bd99;outline-offset:3px;}
.pl-thumb{flex:0 0 56px;height:56px;border-radius:12px;display:flex;align-items:center;justify-content:center;font-weight:900;font-size:1.25rem;color:var(--olive);
  background:linear-gradient(145deg,#efecd9,#c9cdb0);border:3px solid #d8dbc2;}
.pl-title{font-weight:800;font-size:1.02rem;text-transform:uppercase;letter-spacing:.02em;line-height:1.15;color:var(--white);}
.pl-sub{font-weight:600;font-size:.74rem;text-transform:uppercase;letter-spacing:.04em;color:#e6e9d3;margin-top:3px;}
.pl-note{flex:1;font-weight:800;font-size:.72rem;text-transform:uppercase;letter-spacing:.04em;line-height:1.35;color:var(--sage-d);}
@media(max-width:900px){.pl{flex-direction:column;align-items:stretch;gap:6px;}.pl-card{flex:none;}}

/* ---------- tabel ---------- */
.tbl-wrap{max-height:470px;overflow:auto;border-radius:22px;background:var(--cream);border:2px solid var(--sage);margin:.3rem 0 .8rem;}
.tbl-wrap table{width:100%;border-collapse:collapse;font-size:.86rem;color:var(--ink);}
.tbl-wrap th{position:sticky;top:0;background:var(--sage-d);color:var(--white);text-align:left;padding:10px 14px;font-weight:800;
  text-transform:uppercase;letter-spacing:.06em;font-size:.72rem;white-space:nowrap;}
.tbl-wrap td{padding:8px 14px;border-bottom:1px solid rgba(141,149,114,.22);}
.tbl-wrap tr:nth-child(even) td{background:rgba(163,170,131,.16);}
.tbl-wrap tr:hover td{background:rgba(163,170,131,.32);}

/* ---------- tombol ---------- */
.stButton>button{font-weight:800;letter-spacing:.07em;text-transform:uppercase;color:var(--white);background:var(--sage-d);
  border:none;border-radius:16px;padding:.55rem 1.3rem;box-shadow:0 4px 0 rgba(95,102,71,.35);transition:.15s;}
.stButton>button p{color:var(--white) !important;font-weight:800;}
.stButton>button:hover{background:var(--olive);transform:translateY(-1px);color:var(--white);}
.stButton>button:active{transform:translateY(2px);box-shadow:0 1px 0 rgba(95,102,71,.35);}

/* ---------- tab ---------- */
button[data-baseweb="tab"]{background:transparent;}
button[data-baseweb="tab"] p{color:var(--sage-d);font-weight:800;text-transform:uppercase;letter-spacing:.06em;font-size:.8rem;}
button[data-baseweb="tab"]:hover p{color:var(--olive);}
button[data-baseweb="tab"][aria-selected="true"] p{color:var(--olive);}
[data-baseweb="tab-highlight"]{background:var(--olive) !important;height:3px !important;}
[data-baseweb="tab-border"]{background:rgba(141,149,114,.35) !important;}

/* ---------- input, select, slider ---------- */
[data-baseweb="input"]{background:var(--cream) !important;border:2px solid var(--sage) !important;border-radius:999px !important;}
[data-baseweb="input"]:focus-within{border-color:var(--olive) !important;}
[data-baseweb="base-input"]{background:transparent !important;}
input,textarea{color:var(--ink) !important;}
[data-baseweb="select"]>div{background:var(--cream) !important;border:2px solid var(--sage) !important;border-radius:16px !important;color:var(--ink);}
[data-baseweb="select"] div,[data-baseweb="select"] span{color:var(--ink);}
[data-baseweb="popover"] [data-baseweb="menu"],[data-baseweb="popover"] ul{background:var(--cream) !important;}
[data-baseweb="popover"] li{color:var(--ink) !important;}
[data-baseweb="popover"] li:hover{background:rgba(163,170,131,.3) !important;}
[data-testid="stSliderThumbValue"],[data-testid="stTickBarMin"],[data-testid="stTickBarMax"]{color:var(--olive) !important;font-weight:700;}
[data-testid="stCheckbox"] label p{color:var(--ink);font-weight:600;}

/* ---------- alert, kode, progress, spinner ---------- */
[data-testid="stAlert"],[data-testid="stAlertContainer"]{background:rgba(144,152,116,.2) !important;border:2px solid var(--sage);border-radius:20px;color:var(--ink);}
[data-testid="stAlert"] *,[data-testid="stAlertContainer"] *{color:var(--ink) !important;}
[data-testid="stCode"],[data-testid="stCode"] pre,pre{background:var(--cream) !important;border:2px solid var(--sage);border-radius:20px;color:var(--ink) !important;}
[data-testid="stCode"] code,[data-testid="stCode"] span{color:var(--ink) !important;}
[data-testid="stProgress"] [role="progressbar"]>div,.stProgress div[role="progressbar"]>div{background-color:var(--sage-d) !important;}
[data-testid="stProgress"] [role="progressbar"],.stProgress div[role="progressbar"]{background-color:rgba(141,149,114,.25) !important;}
[data-testid="stSpinner"] p{color:var(--olive);font-weight:700;}

/* ---------- footer ---------- */
.footer-band{position:relative;overflow:hidden;margin-top:40px;padding:24px 150px 24px 34px;border-radius:40px;background:var(--sage-d);
  box-shadow:0 5px 0 rgba(95,102,71,.3);text-align:left;}
.footer-band .ft{font-weight:900;font-size:1.1rem;letter-spacing:.08em;text-transform:uppercase;color:var(--white);}
.footer-band p{color:#eef0dc !important;font-weight:600;font-size:.76rem;letter-spacing:.05em;text-transform:uppercase;margin:.35rem 0 0;}
.footer-band .flower{width:130px;height:130px;right:6px;bottom:-26px;}
</style>
""".replace("__FLOWER__", FLOWER_URI)


def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)


def esc(x):
    return _html.escape(str(x))


TEAM = [
    ("Vione Misi Alrizenda", "5052251017"),
    ("Stella Clarissa Widyadhana", "5052251019"),
    ("Arivina Chrisdila Santoso", "5052251026"),
    ("Wafiq Nur Faizah", "5052251028"),
    ("Naura Fitria Ramadhani", "5052251037"),
]


def hero(title, tagline, badge=None, team=None):
    badge_html = (f'<div class="pill"><span class="pill-ic">♫</span><span class="pill-in">{esc(badge)}</span></div>'
                  if badge else "")
    if team:
        badge_html += '<div class="team">' + "".join(
            f'<div class="team-m"><b>{esc(n)}</b><span>{esc(nim)}</span></div>' for n, nim in team
        ) + "</div>"
    st.markdown(
        '<div class="hero"><div class="ring"></div><div class="disc vinyl"></div>'
        '<div class="ctls"><span>⏸</span><span>▶</span></div><div class="flower"></div>'
        f'<div class="hero-body"><div class="hero-title">{esc(title)}!</div><div class="hero-line"></div>'
        f'<div class="hero-sub">{esc(tagline)}</div>{badge_html}</div></div>',
        unsafe_allow_html=True,
    )


def brand_html(n):
    return ('<div class="brand"><div class="brand-text">Spotify Explorer'
            f'<small>{n:,} lagu · PSDA</small></div><div class="disc avatar"></div></div>')


def footer():
    st.markdown(
        '<div class="footer-band"><div class="flower"></div><div class="ft">Spotify Data Explorer</div>'
        "<p>Introduction to Data Structures and Algorithms (PSDA) · Vione · Stella · Ivy · Wafiq · Naura</p></div>",
        unsafe_allow_html=True,
    )


def _cell(v):
    if isinstance(v, (bool, np.bool_)):
        return "✓" if v else "✗"
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return "–"
    return esc(v)


def show_df(df):
    """Tabel bertema (HTML) - menggantikan st.dataframe agar warna ikut tema."""
    show_index = not (isinstance(df.index, pd.RangeIndex) and df.index.start == 0)
    head = ("<th>#</th>" if show_index else "") + "".join(f"<th>{esc(c)}</th>" for c in df.columns)
    body = []
    for idx, row in zip(df.index, df.itertuples(index=False)):
        cells = (f"<td>{esc(idx)}</td>" if show_index else "") + "".join(f"<td>{_cell(v)}</td>" for v in row)
        body.append(f"<tr>{cells}</tr>")
    st.markdown(
        f'<div class="tbl-wrap"><table><thead><tr>{head}</tr></thead><tbody>{"".join(body)}</tbody></table></div>',
        unsafe_allow_html=True,
    )


def playlist(items):
    """items = [(judul, sub, catatan), ...] -> kartu ala playlist."""
    out = []
    for i, (title, sub, note) in enumerate(items, 1):
        cls = "pl-card sel" if i == 1 else "pl-card"
        out.append(
            f'<div class="pl"><div class="{cls}"><div class="pl-thumb">{i}</div>'
            f'<div><div class="pl-title">{esc(title)}</div><div class="pl-sub">{esc(sub)}</div></div></div>'
            f'<div class="pl-note">{esc(note)}</div></div>'
        )
    st.markdown("".join(out), unsafe_allow_html=True)


def songs_playlist(res):
    playlist([(r.track_name, r.artist_name, f"Popularity {r.popularity} · {r.year} · {r.genre}")
              for r in res.itertuples(index=False)])


def chart(fig):
    fig.update_layout(margin=dict(l=10, r=10, t=50, b=10))
    st.plotly_chart(fig, theme=None)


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
    # kind -> (warna isi, warna teks)
    colors = {"root": (OLIVE, WHITE), "genre": (SAGE_D, WHITE), "artist": ("#d3d6bb", INK), "track": (CREAM, INK)}
    lines = [
        "digraph G {",
        "rankdir=LR;",
        'bgcolor="transparent";',
        f'edge [color="{SAGE_D}", penwidth=1.4];',
        f'node [shape=box, style="rounded,filled", fontname="Helvetica-Bold", fontsize=11, color="{SAGE_D}"];',
    ]
    counter = [0]

    def walk(node, level):
        nid = f"n{counter[0]}"
        counter[0] += 1
        fill, font = colors[node.kind]
        lines.append(f'{nid} [label="{_esc(node.label(emoji=False))}", fillcolor="{fill}", fontcolor="{font}"];')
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
            f'edge [color="{SAGE_D}", fontcolor="{OLIVE}", penwidth=1.3];',
            f'node [shape=ellipse, style=filled, fillcolor="{CREAM}", color="{SAGE_D}", fontcolor="{INK}", '
            'fontname="Helvetica-Bold", fontsize=11];',
        ]
        if self.root is None:
            return "digraph BST {}"
        stack, cnt = [(self.root, "n0")], 1
        while stack:
            node, nid = stack.pop()
            fill = f', fillcolor="{SAGE}"' if nid == "n0" else ""
            lines.append(f'{nid} [label="{_esc(node.key, n)}"{fill}];')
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
def show_rows(ds, idx_list, max_rows=500):
    if not idx_list:
        st.info("Tidak ada data yang cocok.")
        return
    shown = idx_list[:max_rows]
    show_df(ds.df.iloc[shown][DISPLAY_COLS].reset_index(drop=True))
    if len(idx_list) > max_rows:
        st.caption(f"Menampilkan {max_rows:,} dari {len(idx_list):,} hasil.")


# ---------------------------- HOME ----------------------------------
def page_home(ds: Dataset):
    hero("Spotify Data Explorer", "Statistik dataset & algoritma yang ditulis manual",
         badge=f"{ds.n:,} lagu dianalisis", team=TEAM)

    df = ds.df
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Lagu", f"{ds.n:,}")
    c2.metric("Total Artis", f"{df['artist_name'].nunique():,}")
    c3.metric("Total Genre", f"{df['genre'].nunique():,}")
    c4.metric("Rentang Tahun", f"{int(df['year'].min())} – {int(df['year'].max())}")

    st.subheader("Distribusi Lagu Berdasarkan Tahun Rilis")
    fig = px.bar(ds.year_counts, x="year", y="jumlah", labels={"year": "Tahun", "jumlah": "Jumlah lagu"})
    chart(fig)

    top_n = st.slider("Jumlah Top-N", 5, 30, 10)

    st.subheader(f"Top {top_n} Artis (Jumlah Lagu Terbanyak)")
    top_art = ds.artist_counts.head(top_n).rename("jumlah_lagu").reset_index()
    top_art.columns = ["artis", "jumlah_lagu"]
    fig = px.bar(top_art.iloc[::-1], x="jumlah_lagu", y="artis", orientation="h")
    chart(fig)

    st.subheader(f"Top {top_n} Lagu Terpopuler")
    songs_playlist(df.nlargest(top_n, "popularity")[DISPLAY_COLS].reset_index(drop=True))

    st.subheader("Rata-rata Popularity per Genre")
    gs = ds.genre_stats.sort_values("rata_rata", ascending=False)
    fig = px.bar(gs, x="genre", y="rata_rata", hover_data=["jumlah_lagu"],
                 labels={"rata_rata": "Rata-rata popularity", "genre": "Genre"}, height=450)
    chart(fig)


# ---------------------------- SEARCH --------------------------------
def text_search_ui(ds, field):
    label = "judul lagu" if field == "track" else "nama artis"
    items = ds.tracks_l if field == "track" else ds.artists_l
    q = st.text_input(f"Masukkan {label}", key=f"q_{field}")
    c1, c2 = st.columns(2)
    exact = c1.checkbox("Cocok persis (exact match)", key=f"ex_{field}")
    stop = c2.checkbox("Berhenti di kecocokan pertama", key=f"st_{field}")
    if not q.strip():
        st.info(f"Ketik {label} untuk memulai Linear Search (tidak peka huruf besar/kecil).")
        return
    idx, comps, dt = linear_search(items, q.strip().lower(), exact, stop)
    m1, m2, m3 = st.columns(3)
    m1.metric("Hasil ditemukan", f"{len(idx):,}")
    m2.metric("Jumlah perbandingan", f"{comps:,}")
    m3.metric("Waktu eksekusi", ms(dt))
    show_rows(ds, idx)


def page_search(ds: Dataset):
    hero("Music Search", "Cari lagu, artis, dan genre", badge="Linear Search")
    st.caption("Semua pencarian memakai **Linear Search**: data dicek satu per satu dari indeks 0.")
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
    hero("Music Sorting", "Ranking lagu & perbandingan algoritma", badge="5 algoritma sorting")
    st.caption(
        "Algoritma sorting ditulis manual (pure Python). Algoritma O(n²) sangat lambat untuk 1 juta lebih data, "
        "jadi ada pengaturan ukuran sampel / jumlah putaran (Top-K)."
    )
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
            songs_playlist(df.iloc[decode_idx(out[:k])][DISPLAY_COLS].reset_index(drop=True))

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
            playlist([(names[i], "Artis", f"{int(counts[i]):,} lagu") for i in ids])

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
            show_df(res.head(200))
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
            songs_playlist(df.iloc[decode_idx(out[:50])][DISPLAY_COLS].reset_index(drop=True))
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
            show_df(res)
            fig = px.bar(res, x="Algoritma", y="Waktu (ms)", color="Algoritma", log_y=log_y,
                         text="Waktu (ms)", title=f"Waktu eksekusi untuk n = {len(keys):,}")
            fig.update_traces(textposition="outside")
            chart(fig)
            st.caption("Python sorted() ditulis dalam C sehingga jauh lebih cepat; dimasukkan hanya sebagai pembanding.")


# ---------------------------- TREE ----------------------------------
def page_tree(ds: Dataset):
    hero("Music Tree", "Genre → Artis → Lagu & Binary Search Tree", badge="Hierarchical Tree · BST")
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
            fig.update_traces(marker=dict(line=dict(color=BG, width=2)), textfont=dict(color=WHITE, family=FONT))
            chart(fig)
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
    "Home": page_home,
    "Music Search": page_search,
    "Music Sorting": page_sorting,
    "Music Tree": page_tree,
}


def main():
    inject_css()
    nav_col, brand_col = st.columns([3, 1.4])
    with nav_col:
        page = st.radio("Navigasi", list(PAGES), horizontal=True, label_visibility="collapsed", key="nav")
    brand_slot = brand_col.empty()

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
    brand_slot.markdown(brand_html(ds.n), unsafe_allow_html=True)

    PAGES[page](ds)
    footer()


main()
