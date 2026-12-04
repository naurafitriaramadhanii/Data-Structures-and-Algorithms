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
(atau upload lewat sidebar -> "Sumber data").
"""

import glob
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
# 0. TEMA TAMPILAN (dark fantasy: hitam-cokelat, emas, teal, oranye)
# =====================================================================
GOLD, GOLD2, TEAL, ORANGE, CREAM, BROWN = "#e8b04a", "#f6d58a", "#2fc4b8", "#e07a2a", "#e0d4b8", "#5a4326"

pio.templates["fantasy"] = go.layout.Template(layout=go.Layout(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(20,14,10,0.55)",
    font=dict(color=CREAM, family="Lato, Georgia, sans-serif"),
    colorway=[GOLD, TEAL, ORANGE, "#8fd694", "#c9738b", "#7aa7e0", "#d9c27a"],
    xaxis=dict(gridcolor="rgba(232,176,74,0.12)", linecolor=BROWN, zerolinecolor="rgba(232,176,74,0.2)"),
    yaxis=dict(gridcolor="rgba(232,176,74,0.12)", linecolor=BROWN, zerolinecolor="rgba(232,176,74,0.2)"),
    title=dict(font=dict(family="Cinzel, Georgia, serif", color=GOLD2)),
    legend=dict(bgcolor="rgba(0,0,0,0)"),
))
pio.templates.default = "plotly_dark+fantasy"
px.defaults.template = "plotly_dark+fantasy"

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@500;700;900&family=Lato:wght@300;400;700&display=swap');
:root{--gold:#e8b04a;--gold2:#f6d58a;--teal:#2fc4b8;--orange:#e07a2a;--cream:#e0d4b8;--brown:#5a4326;}
.stApp{
  background:
    radial-gradient(1100px 520px at 12% -6%, rgba(32,150,146,.42), transparent 62%),
    radial-gradient(900px 480px at 98% 0%, rgba(214,92,38,.30), transparent 62%),
    linear-gradient(180deg,#0d0a08 0%,#0b0907 45%,#080605 100%);
  background-attachment: fixed; color: var(--cream); font-family:'Lato',Georgia,sans-serif;
}
[data-testid="stHeader"]{background:transparent;}
.block-container{padding-top:2.2rem;max-width:1200px;}
h1,h2,h3,h4{font-family:'Cinzel',Georgia,serif !important;color:var(--gold) !important;letter-spacing:.04em;}
h2,h3{border-bottom:1px solid rgba(232,176,74,.25);padding-bottom:.35rem;}
.stMarkdown p,.stMarkdown li,label,[data-testid="stCaptionContainer"]{color:var(--cream);}
[data-testid="stCaptionContainer"]{color:#a89a78 !important;}
hr{border-color:rgba(232,176,74,.3) !important;}

/* sidebar */
[data-testid="stSidebar"]{background:linear-gradient(180deg,#130e0a,#0a0806);border-right:1px solid var(--brown);}
[data-testid="stSidebar"] [role="radiogroup"] label{padding:.45rem .7rem;border-radius:4px;border:1px solid transparent;border-left:3px solid transparent;transition:.2s;}
[data-testid="stSidebar"] [role="radiogroup"] label:hover{border-color:var(--brown);background:rgba(232,176,74,.07);}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked){background:linear-gradient(90deg,rgba(232,176,74,.22),transparent);border-left:3px solid var(--gold);}
.brand{font-family:'Cinzel',Georgia,serif;font-weight:900;font-size:1.9rem;line-height:1;text-align:center;padding:.4rem 0 .2rem;
  background:linear-gradient(180deg,#fff0c4,#e8b04a 55%,#a8681f);-webkit-background-clip:text;background-clip:text;color:transparent;}
.brand small{display:block;font-size:.62rem;letter-spacing:.45em;margin-top:.35rem;-webkit-text-fill-color:#cdbb8a;color:#cdbb8a;font-weight:500;}
.brand-line{height:1px;margin:.7rem 0 1rem;background:linear-gradient(90deg,transparent,var(--gold),transparent);}

/* hero */
.hero{position:relative;overflow:hidden;border:1px solid var(--brown);border-radius:8px;padding:40px 46px;margin-bottom:26px;
  background:radial-gradient(620px 300px at 10% 0%,rgba(47,196,184,.45),transparent 65%),
             radial-gradient(520px 300px at 100% 100%,rgba(224,100,40,.42),transparent 60%),
             linear-gradient(135deg,#0f1a1a 0%,#120d09 55%,#1c0f08 100%);
  box-shadow:0 0 0 1px #000 inset,0 10px 40px rgba(0,0,0,.6);}
.hero::after{content:"";position:absolute;inset:0;pointer-events:none;background:repeating-linear-gradient(115deg,rgba(255,255,255,.022) 0 2px,transparent 2px 14px);}
.hero-title{font-family:'Cinzel',Georgia,serif;font-weight:900;font-size:3.1rem;line-height:1.05;position:relative;z-index:1;
  background:linear-gradient(180deg,#fff0c4,#e8b04a 55%,#a8681f);-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 3px 6px rgba(0,0,0,.75));}
.hero-sub{font-family:'Cinzel',Georgia,serif;letter-spacing:.35em;font-size:.78rem;color:#cdbb8a;text-transform:uppercase;margin-top:.6rem;position:relative;z-index:1;}
.hero-badge{display:inline-block;margin-top:1.3rem;padding:.55rem 1.5rem;font-family:'Cinzel',Georgia,serif;font-weight:700;letter-spacing:.1em;font-size:.85rem;text-transform:uppercase;
  color:#2a1405;background:linear-gradient(180deg,#f7c25a,#e07a2a);border:2px solid var(--gold2);border-radius:3px;box-shadow:0 0 0 1px #6b3a0c,0 4px 16px rgba(224,122,42,.4);position:relative;z-index:1;}
.hero-cards{position:absolute;right:50px;top:50%;transform:translateY(-50%);display:flex;z-index:1;}
.hcard{width:98px;height:134px;margin-left:-10px;border:2px solid var(--gold);border-radius:8px;display:flex;flex-direction:column;align-items:center;justify-content:center;
  background:linear-gradient(160deg,#245250,#10201f);box-shadow:0 10px 24px rgba(0,0,0,.6),0 0 22px rgba(47,196,184,.28);
  font-family:'Cinzel',Georgia,serif;color:var(--gold2);font-size:.62rem;letter-spacing:.18em;}
.hcard .ic{font-size:2rem;margin-bottom:8px;}
.hcard:nth-child(1){transform:rotate(-12deg) translateY(8px);}
.hcard:nth-child(2){transform:rotate(-2deg);z-index:2;}
.hcard:nth-child(3){transform:rotate(9deg) translateY(6px);}
@media(max-width:1000px){.hero-cards{display:none;}.hero-title{font-size:2.1rem;}.hero{padding:28px 24px;}}

/* intro / lore */
.lore{border-left:3px solid var(--gold);padding:.2rem 0 .2rem 1.2rem;margin:.4rem 0 1.4rem;}
.lore-title{font-family:'Cinzel',Georgia,serif;font-size:1.8rem;font-weight:700;color:var(--gold2);}
.lore-title b{color:var(--gold);}
.lore p{max-width:760px;font-size:1.02rem;line-height:1.65;color:var(--cream);}
.chip{display:inline-block;margin:.2rem .4rem .2rem 0;padding:.28rem .9rem;border:1px solid var(--gold);border-radius:20px;font-family:'Cinzel',Georgia,serif;font-size:.72rem;letter-spacing:.12em;color:var(--gold2);background:rgba(232,176,74,.08);}

/* metric cards */
[data-testid="stMetric"]{background:linear-gradient(160deg,rgba(30,22,14,.94),rgba(14,10,7,.94));border:1px solid var(--brown);border-radius:6px;padding:14px 18px;
  box-shadow:0 0 0 1px rgba(0,0,0,.6) inset,0 6px 22px rgba(0,0,0,.5),0 0 18px rgba(47,196,184,.08);}
[data-testid="stMetricLabel"] p{font-family:'Cinzel',Georgia,serif;color:#b9a678 !important;font-size:.78rem;text-transform:uppercase;letter-spacing:.12em;}
[data-testid="stMetricValue"]{font-family:'Cinzel',Georgia,serif;color:var(--gold2);}

/* buttons */
.stButton>button{font-family:'Cinzel',Georgia,serif;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:#2a1405;
  background:linear-gradient(180deg,#f7c25a,#e07a2a);border:2px solid var(--gold2);border-radius:4px;box-shadow:0 0 0 1px #6b3a0c,0 4px 14px rgba(224,122,42,.35);transition:.15s;}
.stButton>button p{color:#2a1405 !important;font-weight:700;}
.stButton>button:hover{filter:brightness(1.12);transform:translateY(-1px);border-color:#fff1c2;color:#2a1405;}

/* tabs */
button[data-baseweb="tab"]{font-family:'Cinzel',Georgia,serif;letter-spacing:.05em;}
button[data-baseweb="tab"] p{color:#b9a678;}
button[data-baseweb="tab"][aria-selected="true"] p{color:var(--gold2);}
[data-baseweb="tab-highlight"]{background:var(--gold) !important;}
[data-baseweb="tab-border"]{background:rgba(90,67,38,.6) !important;}

/* inputs, expander, alerts, code, tables */
[data-baseweb="input"],[data-baseweb="base-input"],[data-baseweb="select"]>div,[data-baseweb="textarea"]{background:#15100b !important;border-color:var(--brown) !important;}
input,textarea{color:var(--cream) !important;}
[data-testid="stExpander"]{border:1px solid var(--brown);border-radius:6px;background:rgba(18,13,9,.7);}
[data-testid="stAlert"]{background:rgba(20,70,70,.35);border:1px solid rgba(47,196,184,.45);border-radius:6px;}
[data-testid="stCode"] pre,pre{background:#100b08 !important;border:1px solid var(--brown);color:var(--cream) !important;}
[data-testid="stDataFrame"]{border:1px solid var(--brown);border-radius:6px;}
[data-testid="stFileUploader"] section{background:#15100b;border:1px dashed var(--brown);}

/* footer */
.footer-band{margin-top:42px;padding:28px 20px;text-align:center;border-radius:8px;border:1px solid #1d5b58;
  background:linear-gradient(180deg,rgba(18,90,88,.55),rgba(8,40,40,.65));box-shadow:0 0 30px rgba(47,196,184,.12);}
.footer-band .ft{font-family:'Cinzel',Georgia,serif;color:var(--gold2);font-size:1.25rem;font-weight:700;letter-spacing:.05em;}
.footer-band p{color:#a8d8d3 !important;font-size:.85rem;margin:.4rem 0 0;}
</style>
"""


def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)


def hero(title, tagline, badge=None, cards=True):
    cards_html = ""
    if cards:
        cards_html = '<div class="hero-cards">' + "".join(
            f'<div class="hcard"><span class="ic">{ic}</span>{lb}</div>'
            for ic, lb in (("🎼", "GENRE"), ("🎤", "ARTIS"), ("🎵", "LAGU"))
        ) + "</div>"
    badge_html = f'<div class="hero-badge">{badge}</div>' if badge else ""
    st.markdown(
        f'<div class="hero"><div class="hero-title">{title}</div>'
        f'<div class="hero-sub">{tagline}</div>{badge_html}{cards_html}</div>',
        unsafe_allow_html=True,
    )


def footer():
    st.markdown(
        '<div class="footer-band"><div class="ft">Spotify Data Explorer</div>'
        "<p>Introduction to Data Structures and Algorithms (PSDA) · Vione · Stella · Ivy · Wafiq · Naura</p></div>",
        unsafe_allow_html=True,
    )


def show_df(df, **kwargs):
    """Tampilkan tabel dengan warna gelap (fallback ke tabel biasa jika Styler gagal)."""
    try:
        st.dataframe(df.style.set_properties(**{"background-color": "#15100b", "color": CREAM}), **kwargs)
    except Exception:
        st.dataframe(df, **kwargs)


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

    all_csv = list({os.path.basename(f).lower(): os.path.abspath(f)
                    for b in reversed(bases) for f in _walk_files(b, (".csv", ".csv.gz"))}.values())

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
    colors = {"root": "#e8b04a", "genre": "#7fd6cd", "artist": "#f0d9a0", "track": "#e8dcc0"}
    lines = [
        "digraph G {",
        "rankdir=LR;",
        'bgcolor="transparent";',
        'edge [color="#c9a24a", penwidth=1.3];',
        'node [shape=box, style="rounded,filled", fontname="Helvetica", fontsize=11, color="#8a6a2f", fontcolor="#1a120a"];',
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
            'edge [color="#c9a24a", fontcolor="#e8b04a"];',
            'node [shape=ellipse, style=filled, fillcolor="#7fd6cd", color="#8a6a2f", fontcolor="#1a120a", fontname="Helvetica", fontsize=11];',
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
    hero("Spotify Data Explorer", "Data Structures &amp; Algorithms Project", badge=f"{ds.n:,} lagu dianalisis")
    st.markdown(
        '<div class="lore"><div class="lore-title">Apa itu <b>Spotify Data Explorer?</b></div>'
        "<p>Aplikasi web untuk menjelajahi data lagu Spotify. Setiap fitur dibangun dengan struktur data dan "
        "algoritma yang ditulis manual, lalu dibandingkan kecepatannya.</p>"
        '<span class="chip">LINEAR SEARCH</span><span class="chip">BUBBLE · SELECTION · INSERTION · MERGE SORT</span>'
        '<span class="chip">HIERARCHICAL TREE</span><span class="chip">BINARY SEARCH TREE</span></div>',
        unsafe_allow_html=True,
    )

    df = ds.df
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Lagu", f"{ds.n:,}")
    c2.metric("Total Artis", f"{df['artist_name'].nunique():,}")
    c3.metric("Total Genre", f"{df['genre'].nunique():,}")
    c4.metric("Rentang Tahun", f"{int(df['year'].min())} – {int(df['year'].max())}")

    st.subheader("Distribusi Lagu Berdasarkan Tahun Rilis")
    fig = px.bar(ds.year_counts, x="year", y="jumlah", labels={"year": "Tahun", "jumlah": "Jumlah lagu"})
    st.plotly_chart(fig, theme=None)

    left, right = st.columns(2)
    top_n = st.slider("Jumlah Top-N", 5, 30, 10)
    with left:
        st.subheader(f"Top {top_n} Artis (Jumlah Lagu Terbanyak)")
        top_art = ds.artist_counts.head(top_n).rename("jumlah_lagu").reset_index()
        top_art.columns = ["artis", "jumlah_lagu"]
        fig = px.bar(top_art.iloc[::-1], x="jumlah_lagu", y="artis", orientation="h")
        st.plotly_chart(fig, theme=None)
    with right:
        st.subheader(f"Top {top_n} Lagu Terpopuler")
        top_songs = df.nlargest(top_n, "popularity")[DISPLAY_COLS].reset_index(drop=True)
        top_songs.index += 1
        show_df(top_songs)

    st.subheader("Rata-rata Popularity per Genre")
    gs = ds.genre_stats.sort_values("rata_rata", ascending=False)
    fig = px.bar(gs, x="genre", y="rata_rata", hover_data=["jumlah_lagu"],
                 labels={"rata_rata": "Rata-rata popularity", "genre": "Genre"}, height=450)
    st.plotly_chart(fig, theme=None)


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
    hero("Music Sorting", "Ranking lagu &amp; perbandingan algoritma", badge="5 algoritma sorting")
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
            res = df.iloc[decode_idx(out[:k])][DISPLAY_COLS].reset_index(drop=True)
            res.index += 1
            show_df(res)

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
            show_df(res)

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
            res = df.iloc[decode_idx(out[:50])][DISPLAY_COLS].reset_index(drop=True)
            res.index += 1
            show_df(res)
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
            st.plotly_chart(fig, theme=None)
            st.caption("Python sorted() ditulis dalam C sehingga jauh lebih cepat; dimasukkan hanya sebagai pembanding.")


# ---------------------------- TREE ----------------------------------
def page_tree(ds: Dataset):
    hero("Music Tree", "Genre → Artis → Lagu &amp; Binary Search Tree", badge="Hierarchical Tree · BST")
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
        c4.metric("Level tree", "4 (root–lagu)")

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
            st.plotly_chart(fig, theme=None)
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


# ------------------------ ALGORITHM COMPARISON ----------------------
def page_compare(ds: Dataset):
    hero("Algorithm Comparison", "Adu cepat searching &amp; sorting", badge="Benchmark")
    t1, t2 = st.tabs(["Sorting", "Searching"])
    df = ds.df

    with t1:
        st.write("Benchmark waktu eksekusi beberapa ukuran data. Data: sampel acak popularitas.")
        algo_names = [a for a in ALGOS if a != "Python sorted() (Timsort)"]
        chosen = st.multiselect("Algoritma", algo_names, default=algo_names[:4], key="b_algos")
        sizes = st.multiselect("Ukuran data (algoritma O(n²) dibatasi ≤ 5.000)",
                               [500, 1000, 2000, 3000, 4000, 5000, 10_000, 50_000, 100_000, 200_000],
                               default=[500, 1000, 2000, 3000], key="b_sizes")
        if st.button("Jalankan Benchmark Sorting", key="b_run"):
            rows, prog = [], st.progress(0.0)
            total = max(1, len(chosen) * len(sizes))
            done = 0
            for n in sorted(sizes):
                idxs = sample_idx(ds.n, n)
                keys = make_keys(df["popularity"].to_numpy()[idxs], idxs, descending=True)
                for name in chosen:
                    done += 1
                    prog.progress(done / total)
                    if COMPLEXITY[name] == "O(n²)" and n > 5000:
                        continue
                    _, comps, dt = timed(ALGOS[name], keys)
                    rows.append({"Algoritma": name, "n": n, "Waktu (ms)": round(dt * 1000, 3), "Perbandingan": comps})
            prog.empty()
            if rows:
                res = pd.DataFrame(rows)
                fig = px.line(res, x="n", y="Waktu (ms)", color="Algoritma", markers=True, log_y=True,
                              title="Waktu eksekusi vs ukuran data (skala log)")
                st.plotly_chart(fig, theme=None)
                show_df(res.pivot(index="n", columns="Algoritma", values="Waktu (ms)"))
            else:
                st.warning("Tidak ada kombinasi yang dijalankan.")

    with t2:
        st.write("Membandingkan **Linear Search**, **Binary Search** (pada list terurut), dan **BST** untuk pencarian judul lagu.")
        c1, c2 = st.columns(2)
        n = c1.slider("Jumlah data", 1_000, 100_000, 20_000, 1_000, key="s_n")
        q = c2.slider("Jumlah query uji", 10, 200, 50, 10, key="s_q")
        if st.button("Jalankan Benchmark Searching", key="s_run"):
            idxs = sample_idx(ds.n, n)
            names = [ds.tracks_l[i] for i in idxs]
            queries = random.Random(5).sample(names, q)

            t0 = time.perf_counter()
            sorted_names = sorted(names)
            t_sort = time.perf_counter() - t0
            t0 = time.perf_counter()
            bst = BST()
            for i, nm in enumerate(names):
                bst.insert(nm, i)
            t_bst = time.perf_counter() - t0

            stats = {"Linear Search": [0, 0.0], "Binary Search": [0, 0.0], "BST Search": [0, 0.0]}
            for qq in queries:
                _, c, dt = linear_search(names, qq, exact=True, stop_first=True)
                stats["Linear Search"][0] += c
                stats["Linear Search"][1] += dt
                t0 = time.perf_counter()
                _, c = binary_search(sorted_names, qq)
                stats["Binary Search"][0] += c
                stats["Binary Search"][1] += time.perf_counter() - t0
                t0 = time.perf_counter()
                _, c, _ = bst.search(qq)
                stats["BST Search"][0] += c
                stats["BST Search"][1] += time.perf_counter() - t0

            prep = {"Linear Search": 0.0, "Binary Search": t_sort, "BST Search": t_bst}
            cx = {"Linear Search": "O(n)", "Binary Search": "O(log n)", "BST Search": "O(log n) rata-rata, O(n) terburuk"}
            res = pd.DataFrame([{
                "Algoritma": a,
                "Rata-rata perbandingan": round(v[0] / q, 1),
                "Rata-rata waktu (µs)": round(v[1] / q * 1e6, 2),
                "Biaya persiapan (ms)": round(prep[a] * 1000, 2),
                "Kompleksitas": cx[a],
            } for a, v in stats.items()])
            show_df(res)
            a1, a2 = st.columns(2)
            a1.plotly_chart(px.bar(res, x="Algoritma", y="Rata-rata perbandingan", color="Algoritma", log_y=True,
                                   title="Rata-rata perbandingan (log)"), theme=None)
            a2.plotly_chart(px.bar(res, x="Algoritma", y="Rata-rata waktu (µs)", color="Algoritma", log_y=True,
                                   title="Rata-rata waktu per pencarian (log)"), theme=None)
            st.caption("Binary Search & BST butuh persiapan (sorting / membangun tree), tetapi jauh lebih cepat per pencarian.")


# =====================================================================
# 6. MAIN
# =====================================================================
PAGES = {
    "🏠 Home": page_home,
    "🔎 Music Search": page_search,
    "📊 Music Sorting": page_sorting,
    "🌳 Music Tree": page_tree,
    "⚡ Algorithm Comparison": page_compare,
}


def main():
    inject_css()
    st.sidebar.markdown('<div class="brand">Spotify<small>DATA EXPLORER</small></div><div class="brand-line"></div>',
                        unsafe_allow_html=True)
    page = st.sidebar.radio("Navigasi", list(PAGES))
    with st.sidebar.expander("⚙️ Sumber data"):
        path = st.text_input("Path / pola file CSV", DEFAULT_CSV,
                             help="Kosongkan/biarkan default: app otomatis mencari data (lewat notebook .ipynb, subfolder, atau GitHub).")
        ups = st.file_uploader("…atau upload CSV (boleh banyak part)", type="csv", accept_multiple_files=True)

    if ups:
        ds = get_dataset(files=tuple(u.getvalue() for u in ups))
    else:
        found = find_csv_files(path)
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
                    "(cek halaman repo di browser). Jalankan ulang notebook upload sampai sel verifikasi menampilkan ✅, "
                    "atau upload CSV lewat sidebar."
                )
                st.stop()
        ds = get_dataset(paths=tuple(found))
        st.sidebar.caption("Data: " + ", ".join(os.path.basename(f) for f in found))

    PAGES[page](ds)
    footer()


main()
