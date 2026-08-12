import streamlit as st
import streamlit.components.v1 as components
from translator import GalelaTranslator
from live_translate import build_live_translate_html

# Page config
st.set_page_config(
    page_title="Penerjemah Indonesia ⇄ Bahasa Galela",
    page_icon="🌋",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Cached translator
@st.cache_resource
def load_translator():
    return GalelaTranslator("data/kamus.json")

translator = load_translator()

# Global CSS — navy sidebar, topographic map background, gradient banner
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&family=Inter:wght@400;500;600&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}
h1, h2, h3, .banner-title { font-family: 'Poppins', sans-serif; }

/* ---------- App background: soft map-tinted gradient + topographic lines ---------- */
.stApp {
    background:
        linear-gradient(120deg, rgba(255,214,196,0.35) 0%, rgba(255,255,255,0) 30%, rgba(200,230,225,0.35) 65%, rgba(210,225,245,0.4) 100%),
        repeating-radial-gradient(circle at 20% 30%, rgba(120,150,170,0.10) 0px, rgba(120,150,170,0.10) 2px, transparent 3px, transparent 34px),
        repeating-radial-gradient(circle at 80% 70%, rgba(120,150,170,0.10) 0px, rgba(120,150,170,0.10) 2px, transparent 3px, transparent 40px),
        repeating-radial-gradient(circle at 60% 15%, rgba(120,150,170,0.08) 0px, rgba(120,150,170,0.08) 1px, transparent 2px, transparent 26px),
        #fbf9f5;
    background-attachment: fixed;
}

/* Hide default streamlit chrome we don't want */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}

.block-container {
    padding-top: 1.5rem;
    padding-bottom: 3rem;
    max-width: 1100px;
}

/* ---------- Sidebar ---------- */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #163a52 0%, #1f4e6b 55%, #2a6684 100%);
}
section[data-testid="stSidebar"] * {
    color: #eaf2f6 !important;
}
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {
    font-family: 'Poppins', sans-serif;
    font-weight: 600;
}
.sidebar-section-title {
    font-size: 0.95rem;
    font-weight: 600;
    letter-spacing: 0.02em;
    margin: 0.2rem 0 0.6rem 0;
    display: flex;
    align-items: center;
    gap: 0.4rem;
    color: #ffffff !important;
}
.sidebar-label {
    font-size: 0.78rem;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #a9c6d6 !important;
    margin-bottom: 0.4rem;
}
section[data-testid="stSidebar"] hr {
    border-color: rgba(255,255,255,0.15);
    margin: 1.1rem 0;
}
section[data-testid="stSidebar"] div[role="radiogroup"] label {
    background: rgba(255,255,255,0.06);
    border: 1px solid rgba(255,255,255,0.12);
    border-radius: 10px;
    padding: 0.5rem 0.7rem;
    margin-bottom: 0.4rem;
    width: 100%;
    transition: background 0.15s ease;
}
section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    background: rgba(255,255,255,0.14);
}

/* Statistik kamus card */
.stat-card {
    background: rgba(255,255,255,0.09);
    border: 1px solid rgba(255,255,255,0.15);
    border-radius: 14px;
    padding: 0.9rem 1.1rem 1.1rem 1.1rem;
    margin-bottom: 0.4rem;
}
.stat-card .label {
    font-size: 0.78rem;
    color: #a9c6d6 !important;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}
.stat-card .number {
    font-family: 'Poppins', sans-serif;
    font-size: 2.4rem;
    font-weight: 700;
    color: #ffffff !important;
    line-height: 1.2;
}

.sidebar-footer {
    font-size: 0.75rem;
    color: #8fb4c7 !important;
    margin-top: 2rem;
}

/* ---------- Banner ---------- */
.banner {
    background: linear-gradient(120deg, #1f4258 0%, #2c6079 55%, #3d7d92 100%);
    border-radius: 22px;
    padding: 2.6rem 2.4rem;
    text-align: center;
    box-shadow: 0 10px 30px rgba(20,50,70,0.25);
    margin-bottom: 1.6rem;
    position: relative;
    overflow: hidden;
}
.banner-title {
    color: #ffffff;
    font-size: 2.3rem;
    font-weight: 700;
    margin: 0;
}
.banner-sub {
    color: #dcebf0;
    font-size: 0.95rem;
    margin-top: 0.5rem;
    letter-spacing: 0.02em;
}
.banner-method {
    color: #cfe4ea;
    font-size: 0.9rem;
    margin-top: 0.6rem;
}
.banner-emojis {
    margin-top: 1rem;
    font-size: 1.4rem;
    letter-spacing: 0.6rem;
}
.deco-row {
    text-align: center;
    font-size: 1.6rem;
    letter-spacing: 1.4rem;
    margin: 1.1rem 0 1.8rem 0;
    opacity: 0.9;
}

/* ---------- Input / Output cards ---------- */
.panel-title {
    font-family: 'Poppins', sans-serif;
    font-weight: 600;
    font-size: 1.15rem;
    color: #1f4258;
    margin-bottom: 0.15rem;
}
.panel-lang {
    font-size: 0.8rem;
    color: #7a8a96;
    margin-bottom: 0.4rem;
}
div[data-testid="stTextArea"] textarea {
    border-radius: 12px !important;
    border: 1.5px solid #d8e2e8 !important;
    background: #ffffff !important;
    font-size: 1rem !important;
    padding: 0.9rem !important;
    box-shadow: 0 2px 10px rgba(30,60,80,0.05);
}
div[data-testid="stTextArea"] textarea:focus {
    border-color: #3d7d92 !important;
    box-shadow: 0 0 0 3px rgba(61,125,146,0.15) !important;
}

/* ---------- Translate button ---------- */
div.stButton > button {
    width: 100%;
    background: linear-gradient(90deg, #e35d4f 0%, #f0964a 100%);
    color: white;
    font-weight: 600;
    font-size: 1.05rem;
    border: none;
    border-radius: 12px;
    padding: 0.75rem 0;
    box-shadow: 0 8px 20px rgba(227,93,79,0.30);
    transition: transform 0.12s ease, box-shadow 0.12s ease;
}
div.stButton > button:hover {
    transform: translateY(-1px);
    box-shadow: 0 10px 24px rgba(227,93,79,0.40);
    color: white;
}
div.stButton > button:active {
    transform: translateY(0px);
}

/* ---------- Footer banner ---------- */
.footer-banner {
    background: linear-gradient(120deg, #1f4258 0%, #2c6079 100%);
    border-radius: 18px;
    padding: 1rem;
    text-align: center;
    color: #dcebf0;
    font-size: 0.95rem;
    margin-top: 2.2rem;
}

/* Confidence badge */
.conf-badge {
    display: inline-block;
    padding: 0.25rem 0.7rem;
    border-radius: 999px;
    font-size: 0.8rem;
    font-weight: 600;
    margin-top: 0.5rem;
}
.conf-high { background: #e1f5e6; color: #1e7c3a; }
.conf-mid  { background: #fff3d6; color: #a06b0a; }
.conf-low  { background: #fde3e1; color: #b23a2c; }
</style>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown('<div class="sidebar-section-title">⚙️ Pengaturan</div>', unsafe_allow_html=True)

    st.markdown('<div class="sidebar-label">Arah Terjemahan</div>', unsafe_allow_html=True)
    arah_label = st.radio(
        "Arah Terjemahan",
        ["Indonesia → Galela", "Galela → Indonesia"],
        label_visibility="collapsed",
    )
    arah = "id2galela" if arah_label == "Indonesia → Galela" else "galela2id"

    st.markdown("<hr/>", unsafe_allow_html=True)

    st.markdown('<div class="sidebar-section-title">📖 Statistik Kamus</div>', unsafe_allow_html=True)
    st.markdown(f"""
    <div class="stat-card">
        <div class="label">Jumlah Kata</div>
        <div class="number">{translator.jumlah_kata_kamus()}</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<hr/>", unsafe_allow_html=True)

    with st.expander("🌐 Tentang Bahasa Galela"):
        st.markdown(
        "Bahasa Galela adalah bahasa asli masyarakat yang mendiami kawasan "
        "Teluk Galela di ujung utara Pulau Halmahera, Kabupaten Halmahera "
        "Utara, Maluku Utara, dengan penutur yang juga tersebar hingga ke "
        "Pulau Morotai. Berbeda dari bahasa Indonesia yang berakar pada "
        "rumpun Austronesia, bahasa Galela termasuk dalam rumpun bahasa "
        "Halmahera Utara — kelompok bahasa non-Austronesia yang diduga "
        "berkerabat dengan bahasa-bahasa di Kepala Burung, Papua Barat. "
        "Di balik akar bahasanya yang khas, masyarakat Galela juga "
        "mewariskan tradisi lisan yang kaya, mulai dari ungkapan adat "
        "hingga cerita rakyat turun-temurun. Sayangnya, penggunaan bahasa "
        "ini kian terbatas pada generasi tua seiring pergeseran ke bahasa "
        "Indonesia dalam komunikasi sehari-hari. Aplikasi ini dibangun "
        "sebagai salah satu ikhtiar kecil untuk mendokumentasikan dan "
        "melestarikan bahasa Galela lewat teknologi, agar kekayaan bahasa "
        "dan budayanya tetap dapat dipelajari oleh generasi mendatang."
        )

    st.markdown(
        '<div class="sidebar-footer">Made with 💙 di Maluku Utara 🌴</div>',
        unsafe_allow_html=True,
    )

# Banner
st.markdown("""
<div class="banner">
    <div class="banner-title">🌋 Penerjemah Indonesia ⇄ Bahasa Galela</div>
    <div class="banner-sub">Maluku Utara • Galela • Halmahera</div>
    <div class="banner-method">Dibangun dengan metode <b>Rule-Based Machine Translation (RBMT)</b></div>
    <div class="banner-emojis">🌴 🏝️ 🌋</div>
</div>
""", unsafe_allow_html=True)

st.markdown('<div class="deco-row">🌴 ⛰️ 🌊 🌋 🌴</div>', unsafe_allow_html=True)

# Input / Output — terjemahan LIVE (client-side JS, tanpa tombol & tanpa reload)
lang_kiri = "Bahasa Indonesia" if arah == "id2galela" else "Bahasa Galela"
lang_kanan = "Bahasa Galela" if arah == "id2galela" else "Bahasa Indonesia"

live_html = build_live_translate_html(
    kamus_id2galela=translator.kamus_id2galela,
    arah=arah,
    lang_kiri=lang_kiri,
    lang_kanan=lang_kanan,
)
components.html(live_html, height=420, scrolling=False)

# Footer banner
st.markdown("""
<div class="footer-banner">
    🌊 Penerjemah Bahasa Galela 🌋 &nbsp;·&nbsp; Dibuat untuk pelestarian bahasa daerah Halmahera Utara
</div>
""", unsafe_allow_html=True)