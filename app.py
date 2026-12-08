import html
import json
import os
import sys
import uuid
from datetime import datetime

import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Inventaris Barang",
    page_icon="📦",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ---------------------------------------------------------------------------
# Konfigurasi
# ---------------------------------------------------------------------------
# Saat berjalan di browser (stlite/Pyodide), sys.platform == "emscripten".
# Folder /mnt di-mount ke IndexedDB sehingga data tetap ada walau halaman di-refresh.
IS_BROWSER = sys.platform == "emscripten"
DATA_DIR = "/mnt" if IS_BROWSER else os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
DATA_FILE = os.path.join(DATA_DIR, "inventaris.json")

KATEGORI = ["Elektronik", "Alat Tulis", "Makanan & Minuman", "Perabot", "Pakaian", "Lainnya"]
SATUAN = ["pcs", "unit", "box", "pack", "lusin", "kg", "liter"]
PER_HALAMAN = 8


# ---------------------------------------------------------------------------
# Fungsi bantu
# ---------------------------------------------------------------------------
def rupiah(angka):
    return "Rp" + f"{int(angka):,}".replace(",", ".")


def muat_data():
    try:
        with open(DATA_FILE, encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return []


def simpan_data():
    try:
        os.makedirs(DATA_DIR, exist_ok=True)
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(st.session_state.daftar_barang, f, ensure_ascii=False, indent=2)
    except OSError:
        st.toast("Data tidak bisa disimpan permanen.", icon="⚠️")


def cari_barang(id_barang):
    for barang in st.session_state.daftar_barang:
        if barang["id"] == id_barang:
            return barang
    return None


def buat_barang(nama, kategori, harga, jumlah, satuan, stok_min, catatan=""):
    return {
        "id": uuid.uuid4().hex[:8],
        "nama": nama.strip(),
        "kategori": kategori,
        "harga": int(harga),
        "jumlah": int(jumlah),
        "satuan": satuan,
        "stok_min": int(stok_min),
        "catatan": catatan.strip(),
        "dibuat": datetime.now().strftime("%d/%m/%Y %H:%M"),
    }


def ke_dataframe(data):
    kolom = ["nama", "kategori", "harga", "jumlah", "satuan", "stok_min", "catatan", "dibuat"]
    if not data:
        return pd.DataFrame(columns=kolom + ["nilai_stok"])
    df = pd.DataFrame(data)
    for k in kolom:
        if k not in df.columns:
            df[k] = ""
    df = df[kolom]
    df["nilai_stok"] = df["harga"].astype(int) * df["jumlah"].astype(int)
    return df


def normalisasi_import(baris):
    """Ubah satu baris hasil import (CSV/JSON) menjadi data barang yang valid."""
    nama = str(baris.get("nama", "")).strip()
    if not nama or nama.lower() == "nan":
        return None
    try:
        harga = max(0, int(float(baris.get("harga", 0) or 0)))
        jumlah = max(0, int(float(baris.get("jumlah", 0) or 0)))
        stok_min = max(0, int(float(baris.get("stok_min", 0) or 0)))
    except (TypeError, ValueError):
        return None
    kategori = str(baris.get("kategori", "Lainnya"))
    satuan = str(baris.get("satuan", "pcs"))
    catatan = str(baris.get("catatan", "") or "")
    return buat_barang(
        nama,
        kategori if kategori in KATEGORI else "Lainnya",
        harga,
        jumlah,
        satuan if satuan in SATUAN else "pcs",
        stok_min,
        "" if catatan.lower() == "nan" else catatan,
    )


# ---------------------------------------------------------------------------
# Tema Material 3 (burgundy, kalem) + animasi
# ---------------------------------------------------------------------------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

:root{
  --md-primary:#8C3A4B; --md-on-primary:#FFFFFF;
  --md-primary-container:#FFD9DE; --md-on-primary-container:#3B0715;
  --md-secondary-container:#F5DDE0; --md-on-secondary-container:#2C1519;
  --md-tertiary-container:#F4E3C6; --md-on-tertiary-container:#3D2E12;
  --md-error:#B3261E; --md-error-container:#FADAD5; --md-on-error-container:#410E0B;
  --md-surface:#FFF8F7; --md-surface-low:#FCF0F1; --md-surface-c:#F6E9EA; --md-surface-high:#F0E3E4;
  --md-on-surface:#22191A; --md-on-surface-variant:#524345;
  --md-outline:#847375; --md-outline-variant:#D7C1C3;
  --ease:cubic-bezier(.2,0,0,1);

  /* ---- Liquid glass ---- */
  --glass-bg:linear-gradient(145deg, rgba(255,255,255,.62), rgba(255,255,255,.30));
  --glass-bg-soft:linear-gradient(145deg, rgba(255,255,255,.55), rgba(255,255,255,.28));
  --glass-border:1px solid rgba(255,255,255,.70);
  --glass-shadow:0 8px 30px rgba(140,58,75,.10), 0 1px 2px rgba(140,58,75,.06);
  --glass-edge:inset 0 1px 0 rgba(255,255,255,.95), inset 0 -1px 0 rgba(140,58,75,.06);
  --glass-blur:blur(16px) saturate(170%);
}

html, body, [class*="st-"], .stApp, button, input, textarea, select{
  font-family:'Plus Jakarta Sans', system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif;
}
/* Jangan timpa font ikon Material milik Streamlit */
[data-testid="stIconMaterial"], [data-testid="stExpanderIcon"], .material-symbols-rounded{ font-family:'Material Symbols Rounded' !important; }

/* ---------- Latar: gradasi lembut statis (ringan, tanpa animasi berat) ---------- */
.stApp{
  color:var(--md-on-surface);
  background:
    radial-gradient(520px 420px at 12% 8%,  rgba(224,122,142,.42), transparent 70%),
    radial-gradient(560px 460px at 92% 22%, rgba(255,190,170,.45), transparent 70%),
    radial-gradient(620px 520px at 70% 96%, rgba(170,90,120,.34), transparent 70%),
    radial-gradient(480px 400px at 4% 88%,  rgba(255,214,222,.70), transparent 70%),
    linear-gradient(160deg,#FFF6F5 0%,#FBE7EA 55%,#F4D9DF 100%) !important;
}
/* wadah bawaan dibuat transparan agar gradasi terlihat (tanpa mengubah tata letak/scroll) */
[data-testid="stAppViewContainer"], [data-testid="stMain"], [data-testid="stHeader"]{ background:transparent !important; }
header[data-testid="stHeader"]{ background:transparent; }
#MainMenu, footer{ visibility:hidden; }
.block-container{ padding-top:2.2rem; padding-bottom:4rem; max-width:760px; }

/* ---------- Animasi ---------- */
@keyframes m3-in   { from{opacity:0; transform:translateY(10px)} to{opacity:1; transform:none} }
@keyframes m3-fade { from{opacity:0} to{opacity:1} }
@keyframes m3-pop  { 0%{transform:scale(.97); opacity:0} 100%{transform:scale(1); opacity:1} }

/* ---------- Header (kaca) ---------- */
.hero{
  position:relative; overflow:hidden;
  background:var(--glass-bg); border:var(--glass-border); box-shadow:var(--glass-shadow), var(--glass-edge);
  -webkit-backdrop-filter:var(--glass-blur); backdrop-filter:var(--glass-blur);
  color:var(--md-on-primary-container);
  border-radius:28px; padding:22px 24px; margin-bottom:18px;
  animation:m3-in .5s var(--ease) both;
  display:flex; gap:16px; align-items:center;
}
/* kilau cahaya di sudut atas */
.hero::before{
  content:""; position:absolute; inset:0; pointer-events:none;
  background:linear-gradient(115deg, rgba(255,255,255,.65) 0%, rgba(255,255,255,0) 38%);
}
.hero .ikon{
  position:relative; width:52px; height:52px; border-radius:18px; flex:none;
  background:linear-gradient(160deg,#A94C5E,#7A2F3F); color:var(--md-on-primary);
  box-shadow:inset 0 1px 0 rgba(255,255,255,.4), 0 6px 14px rgba(140,58,75,.30);
  display:grid; place-items:center; font-size:26px;
}
.hero > div:last-child{ position:relative; }
.hero h1{ font-size:1.45rem; font-weight:700; margin:0; padding:0; color:inherit; letter-spacing:-.01em; }
.hero p{ margin:2px 0 0; opacity:.78; font-size:.92rem; }

/* ---------- Tabs: kapsul kaca ---------- */
.stTabs [role="tablist"]{
  gap:4px; padding:5px; border-radius:100px;
  background:linear-gradient(145deg, rgba(255,255,255,.50), rgba(255,255,255,.22));
  border:var(--glass-border); box-shadow:var(--glass-shadow), var(--glass-edge);
  -webkit-backdrop-filter:var(--glass-blur); backdrop-filter:var(--glass-blur);
  overflow-x:auto; scrollbar-width:none;
}
.stTabs [role="tablist"]::-webkit-scrollbar{ display:none; }
.stTabs [role="tab"]{
  flex:1 0 auto; justify-content:center; height:42px; padding:0 16px; border-radius:100px;
  color:var(--md-on-surface-variant); background:transparent; border:1px solid transparent;
  transition:background .3s var(--ease), color .3s var(--ease), box-shadow .3s var(--ease), transform .15s var(--ease);
}
.stTabs [role="tab"]:hover{ background:rgba(255,255,255,.35); }
.stTabs [role="tab"]:active{ transform:scale(.97); }
.stTabs [role="tab"][aria-selected="true"]{
  background:linear-gradient(160deg, rgba(255,255,255,.95), rgba(255,255,255,.62));
  border-color:rgba(255,255,255,.9); color:var(--md-primary);
  box-shadow:0 4px 12px rgba(140,58,75,.16), inset 0 1px 0 #fff;
}
.stTabs [role="tab"] p{ font-weight:600; font-size:.9rem; }
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"]{ display:none; }
.stTabs [role="tab"]::after, .stTabs [role="tab"]::before, .stTabs [role="tablist"]::after{ display:none !important; }
.stTabs .react-aria-SelectionIndicator, .stTabs [class*="SelectionIndicator"]{ display:none !important; }
/* grafik: sudut membulat agar serasi dengan kartu kaca */
[data-testid="stVegaLiteChart"], [data-testid="stArrowVegaLiteChart"]{ border-radius:22px; overflow:hidden; border:var(--glass-border); box-shadow:var(--glass-shadow); }
[data-testid="stTabsScrollLeft"], [data-testid="stTabsScrollRight"]{
  background:rgba(255,255,255,.75) !important; border-radius:100px !important; color:var(--md-primary) !important;
  box-shadow:0 2px 8px rgba(140,58,75,.15);
}
.stTabs [role="tabpanel"]{ padding-top:18px; animation:m3-in .38s var(--ease) both; }

/* ---------- Kartu kaca ---------- */
[data-testid="stForm"]{
  background:var(--glass-bg); border:var(--glass-border); box-shadow:var(--glass-shadow), var(--glass-edge);
  -webkit-backdrop-filter:var(--glass-blur); backdrop-filter:var(--glass-blur);
  border-radius:26px; padding:20px 20px 8px;
  animation:m3-pop .4s var(--ease) both;
}
/* form edit di dalam kartu barang: tanpa kaca ganda */
[data-testid="stExpander"] [data-testid="stForm"]{
  background:none; border:none; box-shadow:none; -webkit-backdrop-filter:none; backdrop-filter:none; padding:4px 0 0;
}
div[data-testid="stVerticalBlockBorderWrapper"]{ animation:m3-fade .35s var(--ease) both; }
div[data-testid="stVerticalBlockBorderWrapper"]:has(.item-head){
  background:var(--glass-bg-soft) !important; border:var(--glass-border) !important;
  box-shadow:var(--glass-shadow), var(--glass-edge); border-radius:22px !important;
}

/* ---------- Input (kaca bening) ---------- */
[data-baseweb="input"], [data-baseweb="select"] > div, [data-baseweb="textarea"]{
  border-radius:14px !important; background:rgba(255,255,255,.55) !important;
  border:1px solid rgba(255,255,255,.75) !important;
  box-shadow:inset 0 1px 2px rgba(140,58,75,.06);
  transition:box-shadow .25s var(--ease), background-color .25s var(--ease);
}
[data-baseweb="input"] input, [data-baseweb="textarea"] textarea{ background:transparent !important; }
[data-baseweb="input"]:focus-within, [data-baseweb="select"] > div:focus-within, [data-baseweb="textarea"]:focus-within{
  box-shadow:0 0 0 3px rgba(140,58,75,.20), inset 0 1px 2px rgba(140,58,75,.04); background:rgba(255,255,255,.85) !important;
}
/* input angka: satu lapis kaca saja (tanpa kotak ganda di sekitar tombol +/-) */
[data-testid="stNumberInputContainer"]{
  border-radius:14px !important; background-color:rgba(255,255,255,.55) !important;
  border:1px solid rgba(255,255,255,.75) !important; box-shadow:inset 0 1px 2px rgba(140,58,75,.06); overflow:hidden;
}
[data-testid="stNumberInputContainer"] [data-baseweb="input"], [data-testid="stNumberInputContainer"] [data-baseweb="base-input"],
div[data-testid="stNumberInputContainer"] div[data-baseweb="base-input"]{
  background:transparent !important; background-color:transparent !important; border:none !important; box-shadow:none !important; border-radius:0 !important;
}
[data-testid="stNumberInputContainer"]:focus-within{ box-shadow:0 0 0 3px rgba(140,58,75,.20); background-color:rgba(255,255,255,.85) !important; }
[data-testid="stNumberInput"] button{ background:transparent !important; }
label p{ font-weight:500; color:var(--md-on-surface-variant); }

/* ---------- Tombol ---------- */
.stButton > button, .stDownloadButton > button, [data-testid="stFormSubmitButton"] > button{
  border-radius:100px; font-weight:600; padding:.5rem 1.25rem; min-height:42px;
  border:1px solid rgba(255,255,255,.8); color:var(--md-primary);
  background:linear-gradient(160deg, rgba(255,255,255,.75), rgba(255,255,255,.40));
  box-shadow:0 2px 8px rgba(140,58,75,.10), inset 0 1px 0 #fff;
  transition:background .25s var(--ease), box-shadow .25s var(--ease), transform .12s var(--ease);
}
.stButton > button:hover, .stDownloadButton > button:hover, [data-testid="stFormSubmitButton"] > button:hover{
  background:linear-gradient(160deg, rgba(255,255,255,.95), rgba(255,255,255,.60));
  border-color:#fff; color:var(--md-primary); box-shadow:0 4px 14px rgba(140,58,75,.16), inset 0 1px 0 #fff;
}
.stButton > button:active, .stDownloadButton > button:active, [data-testid="stFormSubmitButton"] > button:active{ transform:scale(.97); }
button[kind="primary"], button[kind="primaryFormSubmit"]{
  background:linear-gradient(170deg,#A94C5E 0%,#7A2F3F 100%) !important;
  color:var(--md-on-primary) !important; border:1px solid rgba(255,255,255,.28) !important;
  box-shadow:0 6px 16px rgba(140,58,75,.30), inset 0 1px 0 rgba(255,255,255,.38) !important;
}
button[kind="primary"]:hover, button[kind="primaryFormSubmit"]:hover{
  box-shadow:0 8px 22px rgba(140,58,75,.38), inset 0 1px 0 rgba(255,255,255,.45) !important;
}
button:disabled{ opacity:.5; }

/* ---------- Metrik ---------- */
[data-testid="stMetric"]{
  background:var(--glass-bg-soft); border:var(--glass-border); box-shadow:var(--glass-shadow), var(--glass-edge);
  border-radius:22px; padding:14px 16px; animation:m3-pop .4s var(--ease) both;
}
[data-testid="stMetricValue"]{ font-size:1.35rem; font-weight:700; color:var(--md-on-surface); }
[data-testid="stMetricLabel"] p{ color:var(--md-on-surface-variant); font-weight:500; }

/* ---------- Expander ---------- */
[data-testid="stExpander"] details{
  border-radius:16px; border:1px solid rgba(255,255,255,.7); background:rgba(255,255,255,.35);
}
[data-testid="stExpander"] summary:hover{ color:var(--md-primary); }

/* ---------- Alert & toast ---------- */
[data-testid="stAlert"]{
  border-radius:18px; border:1px solid rgba(255,255,255,.7);
  box-shadow:0 4px 14px rgba(140,58,75,.08), inset 0 1px 0 rgba(255,255,255,.8);
  animation:m3-in .3s var(--ease) both;
}
[data-testid="stToast"]{
  border-radius:18px; background:rgba(255,255,255,.72);
  -webkit-backdrop-filter:var(--glass-blur); backdrop-filter:var(--glass-blur);
  border:var(--glass-border); box-shadow:var(--glass-shadow);
}
hr{ border-color:rgba(140,58,75,.14) !important; }

/* ---------- Komponen kartu barang (HTML) ---------- */
.item-head{ display:flex; justify-content:space-between; align-items:flex-start; gap:10px; }
.item-nama{ font-weight:700; font-size:1.02rem; color:var(--md-on-surface); line-height:1.3; }
.item-nilai{ font-weight:700; color:var(--md-primary); white-space:nowrap; }
.item-meta{ display:flex; flex-wrap:wrap; gap:6px; margin:8px 0 4px; }
.chip{
  display:inline-flex; align-items:center; gap:4px; font-size:.76rem; font-weight:600;
  padding:3px 10px; border-radius:100px;
  background:rgba(245,221,224,.85); color:var(--md-on-secondary-container);
  border:1px solid rgba(255,255,255,.8);
}
.chip.outline{ background:rgba(255,255,255,.45); border:1px solid rgba(140,58,75,.16); color:var(--md-on-surface-variant); }
.chip.warn{ background:var(--md-tertiary-container); color:var(--md-on-tertiary-container); }
.chip.habis{ background:var(--md-error-container); color:var(--md-on-error-container); }
.item-catatan{ font-size:.85rem; color:var(--md-on-surface-variant); margin-top:4px; }
.bar{ height:6px; border-radius:6px; background:rgba(140,58,75,.12); overflow:hidden; margin-top:8px; }
.bar > span{ display:block; height:100%; border-radius:6px; background:linear-gradient(90deg,#B85A6C,#8C3A4B); transition:width .5s var(--ease); }
.bar > span.warn{ background:#C08A2E; } .bar > span.habis{ background:var(--md-error); }

.kosong{
  text-align:center; padding:36px 16px; border-radius:26px;
  background:var(--glass-bg-soft); border:var(--glass-border); box-shadow:var(--glass-shadow), var(--glass-edge);
  color:var(--md-on-surface-variant); animation:m3-in .4s var(--ease) both;
}
.kosong .big{ font-size:2.4rem; }

.footer-note{ text-align:center; font-size:.78rem; color:var(--md-outline); margin-top:28px; }

/* ---------- Mobile: blur lebih ringan agar tetap mulus ---------- */
@media (max-width:640px){
  :root{ --glass-blur:blur(10px) saturate(150%); }
  /* kartu metrik tetap 2 kolom di HP (hemat ruang) */
  [data-testid="stHorizontalBlock"]:has([data-testid="stMetric"]){ flex-direction:row !important; flex-wrap:nowrap !important; gap:.75rem; }
  [data-testid="stHorizontalBlock"]:has([data-testid="stMetric"]) > [data-testid="stColumn"]{ min-width:0 !important; flex:1 1 0 !important; width:auto !important; }
  [data-testid="stMetricValue"]{ font-size:1.08rem; }
  .block-container{ padding-left:1rem; padding-right:1rem; padding-top:1.4rem; }
  .hero{ padding:18px; border-radius:24px; }
  .hero h1{ font-size:1.2rem; }
  .stTabs [role="tab"]{ padding:0 10px; }
  .stTabs [role="tab"] p{ font-size:.82rem; }
  [data-testid="stForm"]{ padding:16px 14px 4px; }
}

/* Perangkat tanpa dukungan backdrop-filter: kaca jadi lebih pekat agar tetap terbaca */
@supports not ((backdrop-filter:blur(1px)) or (-webkit-backdrop-filter:blur(1px))){
  :root{
    --glass-bg:linear-gradient(145deg, rgba(255,255,255,.88), rgba(255,255,255,.72));
    --glass-bg-soft:linear-gradient(145deg, rgba(255,255,255,.85), rgba(255,255,255,.70));
  }
}

@media (prefers-reduced-motion:reduce){
  *{ animation:none !important; transition:none !important; }
}
</style>
""",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# State
# ---------------------------------------------------------------------------
# Menyiapkan list untuk menyimpan data (dimuat dari penyimpanan bila ada)
if "daftar_barang" not in st.session_state:
    st.session_state.daftar_barang = muat_data()
if "halaman" not in st.session_state:
    st.session_state.halaman = 1

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.markdown(
    """
<div class="hero">
  <div class="ikon">📦</div>
  <div>
    <h1>Aplikasi Inventaris Barang</h1>
    <p>Masukkan data barang untuk mencatat inventaris.</p>
  </div>
</div>
""",
    unsafe_allow_html=True,
)

tab_tambah, tab_daftar, tab_ringkas, tab_data = st.tabs(
    [":material/add_box: Tambah", ":material/inventory_2: Daftar", ":material/insights: Ringkasan", ":material/tune: Data"]
)

# ===========================================================================
# TAB 1 — Form input barang
# ===========================================================================
with tab_tambah:
    with st.form("form_barang", clear_on_submit=True):
        nama = st.text_input("Nama barang", placeholder="mis. Mouse Wireless")

        c1, c2 = st.columns(2)
        with c1:
            kategori = st.selectbox("Kategori", KATEGORI)
            harga = st.number_input("Harga barang (Rp)", min_value=0, step=1000)
            stok_min = st.number_input(
                "Stok minimum", min_value=0, value=5, step=1,
                help="Barang ditandai 'menipis' jika jumlahnya di bawah angka ini.",
            )
        with c2:
            satuan = st.selectbox("Satuan", SATUAN)
            jumlah = st.number_input("Jumlah barang", min_value=1, step=1)
            catatan = st.text_input("Catatan (opsional)", placeholder="mis. Rak A2")

        tombol_tambah = st.form_submit_button(
            "Tambahkan Barang", type="primary", icon=":material/add:", use_container_width=True
        )

        if tombol_tambah:
            if nama.strip() == "":
                st.warning("Nama barang harus diisi.")
            elif harga <= 0:
                st.warning("Harga barang harus lebih dari 0.")
            else:
                # Jika nama + kategori sama sudah ada, stok digabung agar tidak dobel
                sama = next(
                    (
                        b for b in st.session_state.daftar_barang
                        if b["nama"].lower() == nama.strip().lower() and b["kategori"] == kategori
                    ),
                    None,
                )
                if sama:
                    sama["jumlah"] += int(jumlah)
                    sama["harga"] = int(harga)
                    simpan_data()
                    st.success(f"'{sama['nama']}' sudah ada — stok ditambah menjadi {sama['jumlah']} {sama['satuan']}.")
                else:
                    barang = buat_barang(nama, kategori, harga, jumlah, satuan, stok_min, catatan)
                    st.session_state.daftar_barang.append(barang)
                    simpan_data()
                    st.success("Barang berhasil ditambahkan.")
                st.toast("Inventaris diperbarui", icon="✅")

    jml = len(st.session_state.daftar_barang)
    if jml:
        st.caption(f"Saat ini ada **{jml}** jenis barang tercatat. Lihat di tab **Daftar**.")

# ===========================================================================
# TAB 2 — Daftar inventaris (cari, filter, urutkan, kelola)
# ===========================================================================
with tab_daftar:
    st.subheader("Daftar Inventaris")

    if len(st.session_state.daftar_barang) == 0:
        st.markdown(
            '<div class="kosong"><div class="big">🗃️</div>Belum ada barang yang dimasukkan.<br>'
            "Tambahkan lewat tab <b>Tambah</b>.</div>",
            unsafe_allow_html=True,
        )
    else:
        f1, f2 = st.columns([3, 2])
        with f1:
            kata_kunci = st.text_input(
                "Cari", placeholder="Cari nama atau catatan…", label_visibility="collapsed"
            )
        with f2:
            filter_kat = st.selectbox("Kategori", ["Semua kategori"] + KATEGORI, label_visibility="collapsed")

        f3, f4 = st.columns([3, 2])
        with f3:
            urutan = st.selectbox(
                "Urutkan",
                ["Terbaru", "Nama (A–Z)", "Nilai stok tertinggi", "Harga tertinggi", "Jumlah paling sedikit"],
                label_visibility="collapsed",
            )
        with f4:
            hanya_menipis = st.toggle("Hanya stok menipis")

        data = list(st.session_state.daftar_barang)
        if kata_kunci.strip():
            q = kata_kunci.strip().lower()
            data = [b for b in data if q in b["nama"].lower() or q in b.get("catatan", "").lower()]
        if filter_kat != "Semua kategori":
            data = [b for b in data if b["kategori"] == filter_kat]
        if hanya_menipis:
            data = [b for b in data if b["jumlah"] < b.get("stok_min", 0)]

        if urutan == "Terbaru":
            data = data[::-1]
        elif urutan == "Nama (A–Z)":
            data.sort(key=lambda b: b["nama"].lower())
        elif urutan == "Nilai stok tertinggi":
            data.sort(key=lambda b: b["harga"] * b["jumlah"], reverse=True)
        elif urutan == "Harga tertinggi":
            data.sort(key=lambda b: b["harga"], reverse=True)
        else:
            data.sort(key=lambda b: b["jumlah"])

        if not data:
            st.info("Tidak ada barang yang cocok dengan pencarian/filter.")
        else:
            # Paginasi supaya tetap ringan di HP
            total_hal = max(1, -(-len(data) // PER_HALAMAN))
            st.session_state.halaman = min(st.session_state.halaman, total_hal)
            mulai = (st.session_state.halaman - 1) * PER_HALAMAN
            tampil = data[mulai : mulai + PER_HALAMAN]

            st.caption(f"Menampilkan {mulai + 1}–{mulai + len(tampil)} dari {len(data)} barang")

            for barang in tampil:
                nilai_stok = barang["harga"] * barang["jumlah"]
                smin = barang.get("stok_min", 0)

                if barang["jumlah"] == 0:
                    status_chip, kelas_bar = '<span class="chip habis">Habis</span>', "habis"
                elif barang["jumlah"] < smin:
                    status_chip, kelas_bar = '<span class="chip warn">Stok menipis</span>', "warn"
                else:
                    status_chip, kelas_bar = "", ""

                acuan = max(smin * 2, barang["jumlah"], 1)
                persen = min(100, round(barang["jumlah"] / acuan * 100))
                catatan_html = (
                    f'<div class="item-catatan">📝 {html.escape(barang["catatan"])}</div>' if barang.get("catatan") else ""
                )

                with st.container(border=True):
                    st.markdown(
                        f"""
<div class="item-head">
  <div class="item-nama">{html.escape(barang['nama'])}</div>
  <div class="item-nilai">{rupiah(nilai_stok)}</div>
</div>
<div class="item-meta">
  <span class="chip">{html.escape(barang['kategori'])}</span>
  <span class="chip outline">{rupiah(barang['harga'])} / {barang.get('satuan', 'pcs')}</span>
  <span class="chip outline">{barang['jumlah']} {barang.get('satuan', 'pcs')}</span>
  {status_chip}
</div>
{catatan_html}
<div class="bar"><span class="{kelas_bar}" style="width:{persen}%"></span></div>
""",
                        unsafe_allow_html=True,
                    )

                    with st.expander("Kelola barang", icon=":material/edit:"):
                        with st.form(f"edit_{barang['id']}", border=False):
                            e1, e2 = st.columns(2)
                            with e1:
                                j_baru = st.number_input("Jumlah", min_value=0, step=1, value=int(barang["jumlah"]))
                                s_baru = st.number_input("Stok minimum", min_value=0, step=1, value=int(smin))
                            with e2:
                                h_baru = st.number_input("Harga (Rp)", min_value=0, step=1000, value=int(barang["harga"]))
                                c_baru = st.text_input("Catatan", value=barang.get("catatan", ""))
                            b1, b2 = st.columns(2)
                            simpan = b1.form_submit_button("Simpan", type="primary", icon=":material/check:", use_container_width=True)
                            hapus = b2.form_submit_button("Hapus", icon=":material/delete:", use_container_width=True)

                        if simpan:
                            if h_baru <= 0:
                                st.warning("Harga barang harus lebih dari 0.")
                            else:
                                target = cari_barang(barang["id"])
                                if target:
                                    target.update(
                                        jumlah=int(j_baru), harga=int(h_baru),
                                        stok_min=int(s_baru), catatan=c_baru.strip(),
                                    )
                                    simpan_data()
                                    st.toast(f"'{barang['nama']}' diperbarui", icon="✏️")
                                    st.rerun()
                        if hapus:
                            st.session_state.daftar_barang = [
                                b for b in st.session_state.daftar_barang if b["id"] != barang["id"]
                            ]
                            simpan_data()
                            st.toast(f"'{barang['nama']}' dihapus", icon="🗑️")
                            st.rerun()

            if total_hal > 1:
                p1, p2, p3 = st.columns([1, 2, 1])
                if p1.button("‹ Prev", disabled=st.session_state.halaman <= 1, use_container_width=True):
                    st.session_state.halaman -= 1
                    st.rerun()
                p2.markdown(
                    f"<div style='text-align:center;padding-top:10px;color:var(--md-on-surface-variant)'>"
                    f"Halaman {st.session_state.halaman} / {total_hal}</div>",
                    unsafe_allow_html=True,
                )
                if p3.button("Next ›", disabled=st.session_state.halaman >= total_hal, use_container_width=True):
                    st.session_state.halaman += 1
                    st.rerun()

        st.divider()
        total_nilai = sum(b["harga"] * b["jumlah"] for b in st.session_state.daftar_barang)
        st.write("**Jumlah jenis barang:**", len(st.session_state.daftar_barang))
        st.write(f"**Total nilai seluruh stok: {rupiah(total_nilai)}**")

# ===========================================================================
# TAB 3 — Ringkasan
# ===========================================================================
with tab_ringkas:
    st.subheader("Ringkasan")
    df = ke_dataframe(st.session_state.daftar_barang)

    if df.empty:
        st.markdown(
            '<div class="kosong"><div class="big">📊</div>Ringkasan akan muncul setelah ada data barang.</div>',
            unsafe_allow_html=True,
        )
    else:
        menipis = df[df["jumlah"] < df["stok_min"]]
        m1, m2 = st.columns(2)
        m1.metric("Jenis barang", len(df))
        m2.metric("Total unit", f"{int(df['jumlah'].sum()):,}".replace(",", "."))
        m3, m4 = st.columns(2)
        m3.metric("Total nilai stok", rupiah(df["nilai_stok"].sum()))
        m4.metric("Stok menipis", len(menipis))

        st.markdown("##### Nilai stok per kategori")
        per_kat = df.groupby("kategori", as_index=True)["nilai_stok"].sum().sort_values(ascending=False)
        st.bar_chart(per_kat, color="#8C3A4B", height=260, x_label="", y_label="Rp")

        st.markdown("##### 5 barang dengan nilai stok tertinggi")
        top = df.sort_values("nilai_stok", ascending=False).head(5)[["nama", "kategori", "jumlah", "nilai_stok"]]
        st.dataframe(
            top,
            hide_index=True,
            use_container_width=True,
            column_config={
                "nama": "Nama",
                "kategori": "Kategori",
                "jumlah": st.column_config.NumberColumn("Jumlah"),
                "nilai_stok": st.column_config.ProgressColumn(
                    "Nilai stok (Rp)", format="%d", min_value=0, max_value=int(df["nilai_stok"].max()) or 1
                ),
            },
        )

        if not menipis.empty:
            st.markdown("##### Perlu restock")
            for _, r in menipis.sort_values("jumlah").iterrows():
                st.warning(
                    f"**{r['nama']}** — sisa {int(r['jumlah'])} {r['satuan']} (minimum {int(r['stok_min'])})",
                    icon=":material/inventory:",
                )

# ===========================================================================
# TAB 4 — Data: export, import, reset
# ===========================================================================
with tab_data:
    st.subheader("Kelola Data")

    df_all = ke_dataframe(st.session_state.daftar_barang)
    st.markdown("##### Ekspor")
    d1, d2 = st.columns(2)
    d1.download_button(
        "Unduh CSV", data=df_all.to_csv(index=False).encode("utf-8"),
        file_name="inventaris.csv", mime="text/csv", icon=":material/download:",
        use_container_width=True, disabled=df_all.empty,
    )
    d2.download_button(
        "Unduh JSON",
        data=json.dumps(st.session_state.daftar_barang, ensure_ascii=False, indent=2).encode("utf-8"),
        file_name="inventaris.json", mime="application/json", icon=":material/data_object:",
        use_container_width=True, disabled=df_all.empty,
    )

    st.markdown("##### Impor")
    st.caption("File CSV/JSON dengan kolom: nama, kategori, harga, jumlah, satuan, stok_min, catatan.")
    berkas = st.file_uploader("Pilih file", type=["csv", "json"], label_visibility="collapsed")
    mode = st.radio("Mode impor", ["Tambahkan ke data yang ada", "Ganti semua data"], horizontal=True)
    if berkas is not None and st.button("Impor sekarang", type="primary", icon=":material/upload:"):
        try:
            if berkas.name.lower().endswith(".json"):
                mentah = json.loads(berkas.getvalue().decode("utf-8"))
                baris_list = mentah if isinstance(mentah, list) else []
            else:
                baris_list = pd.read_csv(berkas).to_dict("records")
            hasil = [b for b in (normalisasi_import(r) for r in baris_list) if b]
            if not hasil:
                st.warning("Tidak ada baris valid yang bisa diimpor.")
            else:
                if mode.startswith("Ganti"):
                    st.session_state.daftar_barang = hasil
                else:
                    st.session_state.daftar_barang.extend(hasil)
                simpan_data()
                st.success(f"{len(hasil)} barang berhasil diimpor.")
                st.toast("Impor selesai", icon="📥")
        except Exception as e:  # file rusak / format salah
            st.error(f"Gagal membaca file: {e}")

    st.markdown("##### Contoh & reset")
    r1, r2 = st.columns(2)
    if r1.button("Isi data contoh", icon=":material/auto_awesome:", use_container_width=True):
        contoh = [
            ("Laptop ASUS Vivobook", "Elektronik", 7500000, 4, "unit", 2, "Lab komputer"),
            ("Mouse Wireless", "Elektronik", 85000, 3, "pcs", 5, "Rak A2"),
            ("Kertas HVS A4", "Alat Tulis", 52000, 12, "pack", 5, ""),
            ("Spidol Whiteboard", "Alat Tulis", 9000, 30, "pcs", 10, "Warna hitam & biru"),
            ("Air Mineral 600ml", "Makanan & Minuman", 3500, 48, "pcs", 24, ""),
            ("Kursi Lipat", "Perabot", 175000, 10, "unit", 4, "Gudang"),
        ]
        st.session_state.daftar_barang.extend(buat_barang(*c) for c in contoh)
        simpan_data()
        st.toast("Data contoh ditambahkan", icon="✨")
        st.rerun()

    konfirmasi = r2.checkbox("Saya yakin hapus semua")
    if st.button("Hapus semua data", icon=":material/delete_forever:", disabled=not konfirmasi, use_container_width=True):
        st.session_state.daftar_barang = []
        st.session_state.halaman = 1
        simpan_data()
        st.toast("Semua data dihapus", icon="🗑️")
        st.rerun()

    lokasi = "penyimpanan browser (IndexedDB)" if IS_BROWSER else f"file {DATA_FILE}"
    st.caption(f"Data tersimpan otomatis di {lokasi}.")

st.markdown(
    '<div class="footer-note">Dibuat dengan Python + Streamlit · berjalan di browser via stlite</div>',
    unsafe_allow_html=True,
)
