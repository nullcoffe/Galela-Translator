"""
Membangun komponen HTML/JS untuk terjemahan LIVE (real-time saat mengetik).
Seluruh logika RBMT (kamus + afiksasi) di-porting ke JavaScript dan berjalan
sepenuhnya di browser -> tidak ada roundtrip ke server Streamlit, jadi hasil
muncul instan setiap huruf diketik.
"""

import json


AWALAN_ID = [
    "memper", "member", "mempel", "meny", "meng", "mem", "men", "me",
    "diper", "di", "ter", "ber", "ke", "pe", "pen", "peng", "peny"
]
AKHIRAN_ID = ["kan", "an", "i", "nya", "lah", "kah"]


def build_live_translate_html(kamus_id2galela: dict, arah: str, lang_kiri: str, lang_kanan: str) -> str:
    """
    kamus_id2galela : dict Indonesia -> Galela (arah kamus disesuaikan di JS sesuai `arah`)
    arah             : "id2galela" atau "galela2id"
    """
    kamus_json = json.dumps(kamus_id2galela, ensure_ascii=False).replace("</", "<\\/")
    awalan_json = json.dumps(AWALAN_ID)
    akhiran_json = json.dumps(AKHIRAN_ID)

    placeholder_kiri = f"Masukkan teks {lang_kiri}..."
    placeholder_kanan = "Hasil terjemahan akan muncul di sini..."

    html = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@600;700&family=Inter:wght@400;500;600&display=swap');

* {{ box-sizing: border-box; }}
html, body {{
    margin: 0; padding: 0; background: transparent;
    font-family: 'Inter', sans-serif;
}}
.wrap {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 28px;
}}
@media (max-width: 700px) {{
    .wrap {{ grid-template-columns: 1fr; }}
}}
.panel-title {{
    font-family: 'Poppins', sans-serif;
    font-weight: 600;
    font-size: 1.15rem;
    color: #1f4258;
    margin-bottom: 0.15rem;
}}
.panel-lang {{
    font-size: 0.8rem;
    color: #7a8a96;
    margin-bottom: 0.4rem;
}}
textarea {{
    width: 100%;
    height: 180px;
    border-radius: 12px;
    border: 1.5px solid #d8e2e8;
    background: #ffffff;
    font-size: 1rem;
    font-family: 'Inter', sans-serif;
    padding: 0.9rem;
    box-shadow: 0 2px 10px rgba(30,60,80,0.05);
    resize: vertical;
    color: #1f2933;
}}
textarea:focus {{
    outline: none;
    border-color: #3d7d92;
    box-shadow: 0 0 0 3px rgba(61,125,146,0.15);
}}
textarea[disabled] {{
    color: #1f2933;
    -webkit-text-fill-color: #1f2933;
    opacity: 1;
    cursor: default;
}}
.footer-row {{
    margin-top: 14px;
}}
.conf-badge {{
    display: inline-block;
    padding: 0.25rem 0.7rem;
    border-radius: 999px;
    font-size: 0.8rem;
    font-weight: 600;
    font-family: 'Inter', sans-serif;
}}
.conf-high {{ background: #e1f5e6; color: #1e7c3a; }}
.conf-mid  {{ background: #fff3d6; color: #a06b0a; }}
.conf-low  {{ background: #fde3e1; color: #b23a2c; }}
.unknown-box {{
    margin-top: 10px;
    background: #eaf2f8;
    border-radius: 10px;
    padding: 0.6rem 0.9rem;
    font-size: 0.88rem;
    color: #234;
    display: none;
}}
.unknown-box code {{
    background: rgba(0,0,0,0.06);
    padding: 1px 5px;
    border-radius: 5px;
}}
</style>

<div class="wrap">
  <div>
    <div class="panel-title">🗣️ Input</div>
    <div class="panel-lang">{lang_kiri}</div>
    <textarea id="inputBox" placeholder="{placeholder_kiri}"></textarea>
  </div>
  <div>
    <div class="panel-title">🗨️ Hasil Terjemahan</div>
    <div class="panel-lang">{lang_kanan}</div>
    <textarea id="outputBox" placeholder="{placeholder_kanan}" disabled></textarea>
  </div>
</div>

<div class="footer-row">
  <span id="confBadge" class="conf-badge" style="display:none;"></span>
  <div id="unknownBox" class="unknown-box"></div>
</div>

<script>
const KAMUS_ID2GALELA = {kamus_json};
const KAMUS_GALELA2ID = {{}};
for (const k in KAMUS_ID2GALELA) {{
    // key kamus balik HARUS dinormalisasi sama seperti teks input,
    // supaya "Si'do'oha'wa" (di kamus) bisa ketemu waktu user ketik "sidoohawa"
    const galelaKey = normalisasi(KAMUS_ID2GALELA[k]);
    if (galelaKey && !KAMUS_GALELA2ID.hasOwnProperty(galelaKey)) {{
        KAMUS_GALELA2ID[galelaKey] = k;
    }}
}}
const AWALAN_ID = {awalan_json};
const AKHIRAN_ID = {akhiran_json};
const ARAH = "{arah}";

function normalisasi(teks) {{
    teks = teks.toLowerCase().trim();
    teks = teks.replace(/[^\\w\\s]/g, "");
    return teks;
}}

function cariKataDasar(kata, arahSisi) {{
    const kamus = arahSisi === "id" ? KAMUS_ID2GALELA : KAMUS_GALELA2ID;

    if (kamus.hasOwnProperty(kata)) return kamus[kata];

    if (arahSisi === "id") {{
        for (const awalan of AWALAN_ID) {{
            if (kata.startsWith(awalan) && kata.length > awalan.length) {{
                const dasar = kata.slice(awalan.length);
                if (kamus.hasOwnProperty(dasar)) return kamus[dasar];
            }}
        }}
    }}

    for (const akhiran of AKHIRAN_ID) {{
        if (kata.endsWith(akhiran) && kata.length > akhiran.length) {{
            const dasar = kata.slice(0, -akhiran.length);
            if (kamus.hasOwnProperty(dasar)) return kamus[dasar];
        }}
    }}

    if (arahSisi === "id") {{
        for (const awalan of AWALAN_ID) {{
            if (kata.startsWith(awalan)) {{
                const sisa = kata.slice(awalan.length);
                for (const akhiran of AKHIRAN_ID) {{
                    if (sisa.endsWith(akhiran)) {{
                        const dasar = sisa.slice(0, -akhiran.length);
                        if (kamus.hasOwnProperty(dasar)) return kamus[dasar];
                    }}
                }}
            }}
        }}
    }}

    return null;
}}

function translateLive(teks) {{
    const teksBersih = normalisasi(teks);
    const outputBox = document.getElementById("outputBox");
    const confBadge = document.getElementById("confBadge");
    const unknownBox = document.getElementById("unknownBox");

    if (!teksBersih) {{
        outputBox.value = "";
        confBadge.style.display = "none";
        unknownBox.style.display = "none";
        return;
    }}

    const arahSisi = ARAH === "id2galela" ? "id" : "galela";
    const kataList = teksBersih.split(/\\s+/);
    const hasilKata = [];
    const kataHilang = [];
    let ditemukan = 0;

    for (const kata of kataList) {{
        const hasil = cariKataDasar(kata, arahSisi);
        if (hasil) {{
            hasilKata.push(hasil);
            ditemukan += 1;
        }} else {{
            hasilKata.push("[" + kata + "]");
            kataHilang.push(kata);
        }}
    }}

    outputBox.value = hasilKata.join(" ");

    const total = kataList.length;
    const confPct = Math.round((ditemukan / total) * 100);
    let confClass = "conf-low";
    if (confPct >= 80) confClass = "conf-high";
    else if (confPct >= 50) confClass = "conf-mid";

    confBadge.className = "conf-badge " + confClass;
    confBadge.textContent = "Confidence: " + confPct + "% (" + ditemukan + "/" + total + " kata dikenal)";
    confBadge.style.display = "inline-block";

    if (kataHilang.length > 0) {{
        unknownBox.innerHTML = "⚠️ Kata tidak dikenal: " + kataHilang.map(k => "<code>" + k + "</code>").join(", ");
        unknownBox.style.display = "block";
    }} else {{
        unknownBox.style.display = "none";
    }}
}}

document.getElementById("inputBox").addEventListener("input", function(e) {{
    translateLive(e.target.value);
}});
</script>
"""
    return html