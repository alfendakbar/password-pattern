import random
from pathlib import Path
import streamlit as st

# ==============================================================================
# KONFIGURASI HALAMAN
# ==============================================================================
st.set_page_config(
    page_title="Pengenalan Pola Password",
    page_icon="🔐",
    layout="centered",
)

# ==============================================================================
# KONSTANTA
# ==============================================================================
KATA_SENSOR = (
    "fuck", "shit", "bitch", "ass", "dick", "cock", "porn", "sex",
    "pussy", "cunt", "bastard", "whore", "slut", "nigger", "faggot",
)

LOOKALIKE_NOTES = {
    "O": "Huruf kapital 'O' (ASCII 79) — mirip secara visual dengan angka '0' (ASCII 48).",
    "0": "Angka nol '0' (ASCII 48) — mirip secara visual dengan huruf 'O' (ASCII 79).",
    "l": "Huruf kecil 'l' (ASCII 108) — mirip dengan angka '1' (ASCII 49) & huruf 'I' (ASCII 73).",
    "1": "Angka satu '1' (ASCII 49) — mirip dengan huruf 'l' (ASCII 108) & huruf 'I' (ASCII 73).",
    "I": "Huruf kapital 'I' (ASCII 73) — mirip dengan huruf 'l' (ASCII 108) & angka '1' (ASCII 49).",
    "\u041e": "HOMOGLYPH! Ini huruf Sirilik 'О' (U+041E), bukan huruf Latin 'O' (U+004F).",
}


# ==============================================================================
# FUNGSI INTI: PEMBACAAN REPRESENTASI KARAKTER (ASCII / UNICODE)
# ==============================================================================
def deteksi_jenis_karakter(ch: str) -> str:
    """
    Menentukan jenis 1 karakter berdasarkan representasi Unicode / ASCII:
    - Huruf  : ASCII 65-90 (A-Z), 97-122 (a-z), atau alfabet Unicode (isalpha)
    - Angka  : ASCII 48-57 (0-9), atau digit Unicode (isdigit)
    - Spasi  : Whitespace (isspace)
    - Simbol : Selain huruf, angka, dan spasi
    """
    if ch.isalpha():
        return "Huruf"
    if ch.isdigit():
        return "Angka"
    if ch.isspace():
        return "Whitespace"
    return "Simbol"


def classify_single_char(raw_text: str) -> dict:
    """Modul 1: Validasi tepat 1 karakter & pembacaan kode ASCII/Unicode."""
    cleaned = raw_text.strip()

    if len(cleaned) == 0:
        return {
            "cleaned": cleaned,
            "panjang": 0,
            "kode": "-",
            "prediksi": "Invalid_Kosong",
            "catatan": "String kosong atau hanya berisi whitespace (spasi/tab/enter).",
        }

    if len(cleaned) > 1:
        kode = ", ".join(f"U+{ord(c):04X}" for c in cleaned[:6])
        if len(cleaned) > 6:
            kode += ", ..."
        catatan = f"Panjang = {len(cleaned)} karakter (validasi karakter tunggal mensyaratkan tepat 1 karakter)."
        if cleaned == "e\u0301":
            catatan = (
                "Kasus Error Analysis: Secara visual tampak 1 huruf 'é', "
                "namun tersusun dari 2 code point NFD (U+0065 + U+0301)."
            )
        return {
            "cleaned": cleaned,
            "panjang": len(cleaned),
            "kode": kode,
            "prediksi": "Invalid_Panjang",
            "catatan": catatan,
        }

    ch = cleaned
    code = ord(ch)
    kode = f"Dec: {code} | U+{code:04X}"
    pred = deteksi_jenis_karakter(ch)

    return {
        "cleaned": cleaned,
        "panjang": 1,
        "kode": kode,
        "prediksi": pred,
        "catatan": LOOKALIKE_NOTES.get(ch, "Karakter tunggal valid."),
    }


def analyze_password_pattern(raw_text: str) -> dict:
    """Modul 2: Klasifikasi & ekstraksi pola password murni lewat loop ASCII/Unicode."""
    cleaned = raw_text.strip()

    if len(cleaned) == 0:
        return {
            "kategori": "Kosong / Whitespace",
            "huruf": "-",
            "angka": "-",
            "simbol": "-",
            "p_h": 0.0,
            "p_a": 0.0,
            "p_s": 0.0,
        }

    huruf, angka, simbol = [], [], []
    for ch in cleaned:
        jenis = deteksi_jenis_karakter(ch)
        if jenis == "Huruf":
            huruf.append(ch)
        elif jenis == "Angka":
            angka.append(ch)
        elif jenis == "Simbol":
            simbol.append(ch)

    has_h, has_a, has_s = bool(huruf), bool(angka), bool(simbol)
    if has_h and not has_a and not has_s:
        kat = "Huruf Saja"
    elif has_a and not has_h and not has_s:
        kat = "Angka Saja"
    elif has_s and not has_h and not has_a:
        kat = "Simbol Saja"
    elif has_h and has_a and not has_s:
        kat = "Campuran (Huruf & Angka)"
    else:
        kat = "Campuran dengan Simbol"

    total = len(huruf) + len(angka) + len(simbol)
    return {
        "kategori": kat,
        "huruf": "".join(huruf) if huruf else "-",
        "angka": "".join(angka) if angka else "-",
        "simbol": "".join(simbol) if simbol else "-",
        "p_h": (len(huruf) / total * 100) if total else 0.0,
        "p_a": (len(angka) / total * 100) if total else 0.0,
        "p_s": (len(simbol) / total * 100) if total else 0.0,
    }


# ==============================================================================
# MUAT SAMPEL DATASET LOKAL (DI-CACHE)
# ==============================================================================
@st.cache_data
def load_dataset_pool() -> dict:
    """Memuat sampel password sopan & bervariasi dari dataset lokal SecLists."""
    kandidat_path = [
        Path("../10-million-password-list-top-1000000.txt"),
        Path("10-million-password-list-top-1000000.txt"),
    ]
    file_path = next((p for p in kandidat_path if p.exists()), None)

    if file_path is None:
        return {
            "Huruf Saja": ["qwerty", "dragon", "password", "sunshine"],
            "Angka Saja": ["123456", "20261227", "000000", "987654"],
            "Campuran (Huruf & Angka)": ["abc123", "1qaz2wsx", "admin2026", "O0l1I"],
            "Campuran dengan Simbol": ["0.0.000", "user_01!", "pass@2026", "hello_world!"],
            "Simbol Saja": ["*****", "??????", "!@#$%"],
        }

    pool = {
        "Huruf Saja": [],
        "Angka Saja": [],
        "Campuran (Huruf & Angka)": [],
        "Campuran dengan Simbol": [],
        "Simbol Saja": [],
    }

    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        for i, line in enumerate(f):
            if i >= 50000:
                break
            pwd = line.strip()
            if not pwd or any(k in pwd.lower() for k in KATA_SENSOR):
                continue

            kat = analyze_password_pattern(pwd)["kategori"]
            if kat in pool and len(pool[kat]) < 100:
                pool[kat].append(pwd)

    return {k: v for k, v in pool.items() if v}


# ==============================================================================
# STATE & CALLBACK
# ==============================================================================
pool_password = load_dataset_pool()

if "input_teks" not in st.session_state:
    st.session_state.input_teks = ""
if "sudah_cek" not in st.session_state:
    st.session_state.sudah_cek = False


def cb_generate_random():
    kategori_acak = random.choice(list(pool_password.keys()))
    st.session_state.input_teks = random.choice(pool_password[kategori_acak])
    st.session_state.sudah_cek = False


def cb_set_sample(teks: str):
    st.session_state.input_teks = teks
    st.session_state.sudah_cek = False


def cb_cek():
    st.session_state.sudah_cek = True


# ==============================================================================
# ANTARMUKA UTAMA
# ==============================================================================
st.title("Password Pattern Inspector")
st.caption("Pengenalan Pola Karakter pada Data Password Berbasis ASCII dan Unicode")

st.text_input(
    "Input Karakter atau Password",
    key="input_teks",
    placeholder="Ketik teks/karakter di sini, atau klik Generate Random Password...",
    on_change=cb_cek,
)

col1, col2 = st.columns(2)
with col1:
    st.button("Cek Pola", type="primary", use_container_width=True, on_click=cb_cek)
with col2:
    st.button("Generate Random Password", use_container_width=True, on_click=cb_generate_random)

with st.expander("Sampel Cepat Edge Cases"):
    b1, b2, b3, b4, b5, b6 = st.columns(6)
    b1.button("'O'", use_container_width=True, on_click=cb_set_sample, args=("O",))
    b2.button("'0'", use_container_width=True, on_click=cb_set_sample, args=("0",))
    b3.button("'l'", use_container_width=True, on_click=cb_set_sample, args=("l",))
    b4.button("'1'", use_container_width=True, on_click=cb_set_sample, args=("1",))
    b5.button("' O '", use_container_width=True, on_click=cb_set_sample, args=(" O ",))
    b6.button("Kosong", use_container_width=True, on_click=cb_set_sample, args=("   ",))

    b7, b8 = st.columns(2)
    b7.button("Sirilik 'О' (U+041E)", use_container_width=True, on_click=cb_set_sample, args=("\u041e",))
    b8.button("Combining 'é' (NFD)", use_container_width=True, on_click=cb_set_sample, args=("e\u0301",))

# ==============================================================================
# HASIL ANALISIS
# ==============================================================================
if st.session_state.sudah_cek:
    teks = st.session_state.input_teks
    res1 = classify_single_char(teks)
    res2 = analyze_password_pattern(teks)

    st.divider()
    st.markdown(f"**Input Asli:** `{repr(teks)}` &nbsp;|&nbsp; **Hasil Praproses:** `{repr(res1['cleaned'])}`")

    # Hasil Utama: Pola Password
    with st.container(border=True):
        st.markdown("**Klasifikasi & Ekstraksi Pola Password (ASCII/Unicode)**")
        st.subheader(res2["kategori"])
        m1, m2, m3 = st.columns(3)
        m1.metric("Huruf", f"{res2['p_h']:.1f}%", delta=res2["huruf"], delta_color="off")
        m2.metric("Angka", f"{res2['p_a']:.1f}%", delta=res2["angka"], delta_color="off")
        m3.metric("Simbol", f"{res2['p_s']:.1f}%", delta=res2["simbol"], delta_color="off")

    # Section Tambahan (Tertutup Default): Validasi Karakter Tunggal
    with st.expander("Validasi Karakter Tunggal (ASCII/Unicode)", expanded=False):
        st.subheader(res1["prediksi"])
        c1, c2 = st.columns(2)
        c1.metric("Panjang Karakter", res1["panjang"])
        c2.metric("Kode ASCII / Unicode", res1["kode"])

        if res1["prediksi"].startswith("Invalid"):
            st.warning(res1["catatan"])
        elif res1["cleaned"] in LOOKALIKE_NOTES:
            st.info(res1["catatan"])
        else:
            st.success(res1["catatan"])
