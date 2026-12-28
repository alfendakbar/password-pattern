"""
Logika inti pengenalan pola karakter dan string password.
Seluruh pengecekan menggunakan representasi kode ASCII dan Unicode (tanpa Regex).
"""

from __future__ import annotations

from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent

# Kata kasar disaring khusus saat memilih contoh tampilan/random demo.
# Perhitungan statistik 10.000 data di eksperimen tetap menggunakan data mentah apa adanya.
KATA_SENSOR = (
    "fuck", "shit", "bitch", "ass", "dick", "cock", "porn", "sex",
    "pussy", "cunt", "bastard", "whore", "slut", "nigger", "faggot",
)

LOOKALIKE_NOTES = {
    "O": "Huruf kapital 'O' (ASCII 79), sering tertukar dengan angka '0' (ASCII 48).",
    "0": "Angka nol '0' (ASCII 48), sering tertukar dengan huruf 'O' (ASCII 79).",
    "l": "Huruf kecil 'l' (ASCII 108), mirip dengan angka '1' (ASCII 49) dan huruf 'I' (ASCII 73).",
    "1": "Angka satu '1' (ASCII 49), mirip dengan huruf 'l' (ASCII 108) dan huruf 'I' (ASCII 73).",
    "I": "Huruf kapital 'I' (ASCII 73), mirip dengan huruf 'l' (ASCII 108) dan angka '1' (ASCII 49).",
    "\u041e": "Homoglyph: ini huruf Sirilik 'О' (U+041E), bukan huruf Latin 'O' (U+004F).",
}


def find_dataset_path() -> Path | None:
    """Mencari file dataset SecLists di folder /data atau lokasi sekitar proyek."""
    kandidat = [
        ROOT_DIR / "data" / "10-million-password-list-top-1000000.txt",
        ROOT_DIR / "10-million-password-list-top-1000000.txt",
        ROOT_DIR.parent / "10-million-password-list-top-1000000.txt",
    ]
    return next((p for p in kandidat if p.exists()), None)


def deteksi_jenis_karakter(ch: str, mode: str = "unicode") -> str:
    """
    Menentukan jenis 1 karakter berdasarkan kode ASCII atau standar Unicode.

    mode='ascii':
      - 65..90 (A-Z) dan 97..122 (a-z) -> Huruf
      - 48..57 (0-9)                   -> Angka
      - 9, 10, 11, 12, 13, 32          -> Whitespace
      - selain itu                     -> Simbol

    mode='unicode':
      - ch.isalpha() -> Huruf (termasuk huruf beraksen & aksara non-Latin)
      - ch.isdigit() -> Angka (termasuk digit Unicode)
      - ch.isspace() -> Whitespace
      - selain itu   -> Simbol
    """
    if mode == "ascii":
        code = ord(ch)
        if 65 <= code <= 90 or 97 <= code <= 122:
            return "Huruf"
        if 48 <= code <= 57:
            return "Angka"
        if code in (9, 10, 11, 12, 13, 32):
            return "Whitespace"
        return "Simbol"

    if mode == "unicode":
        if ch.isalpha():
            return "Huruf"
        if ch.isdigit():
            return "Angka"
        if ch.isspace():
            return "Whitespace"
        return "Simbol"

    raise ValueError("Parameter mode harus 'ascii' atau 'unicode'.")


def classify_single_char(
    raw_text: str,
    strip_whitespace: bool = True,
    mode: str = "unicode",
) -> dict:
    """
    Modul 1: Praproses dan klasifikasi karakter tunggal (syarat tepat 1 karakter).
    """
    cleaned = raw_text.strip() if strip_whitespace else raw_text

    if len(cleaned) == 0:
        return {
            "input": repr(raw_text),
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

        catatan = f"Panjang = {len(cleaned)} karakter (validasi karakter tunggal butuh tepat 1 karakter)."
        if cleaned == "e\u0301":
            catatan = (
                "Kasus error analysis: secara visual terlihat 1 huruf 'é', "
                "tetapi tersusun dari 2 code point NFD (U+0065 dan U+0301)."
            )

        return {
            "input": repr(raw_text),
            "cleaned": cleaned,
            "panjang": len(cleaned),
            "kode": kode,
            "prediksi": "Invalid_Panjang",
            "catatan": catatan,
        }

    ch = cleaned
    code = ord(ch)
    kode = f"Dec: {code} | U+{code:04X}"
    prediksi = deteksi_jenis_karakter(ch, mode=mode)
    if prediksi == "Whitespace":
        prediksi = "Simbol"

    return {
        "input": repr(raw_text),
        "cleaned": cleaned,
        "panjang": 1,
        "kode": kode,
        "prediksi": prediksi,
        "catatan": LOOKALIKE_NOTES.get(ch, f"Karakter tunggal valid (mode {mode.upper()})."),
    }


def analyze_password_pattern(
    raw_text: str,
    strip_whitespace: bool = True,
    mode: str = "unicode",
) -> dict:
    """
    Modul 2: Klasifikasi kategori pola password dan ekstraksi tiap jenis karakter
    dengan membaca satu per satu karakter menggunakan ASCII/Unicode.
    """
    cleaned = raw_text.strip() if strip_whitespace else raw_text

    if len(cleaned) == 0:
        return {
            "input": repr(raw_text),
            "kategori": "Kosong / Whitespace",
            "huruf": "-",
            "angka": "-",
            "simbol": "-",
            "p_h": 0.0,
            "p_a": 0.0,
            "p_s": 0.0,
            "komposisi": "0% H | 0% A | 0% S",
        }

    huruf, angka, simbol = [], [], []
    for ch in cleaned:
        jenis = deteksi_jenis_karakter(ch, mode=mode)
        if jenis == "Huruf":
            huruf.append(ch)
        elif jenis == "Angka":
            angka.append(ch)
        elif jenis == "Simbol":
            simbol.append(ch)

    has_h, has_a, has_s = bool(huruf), bool(angka), bool(simbol)
    if has_h and not has_a and not has_s:
        kategori = "Huruf Saja"
    elif has_a and not has_h and not has_s:
        kategori = "Angka Saja"
    elif has_s and not has_h and not has_a:
        kategori = "Simbol Saja"
    elif has_h and has_a and not has_s:
        kategori = "Campuran (Huruf & Angka)"
    else:
        kategori = "Campuran dengan Simbol"

    total = len(huruf) + len(angka) + len(simbol)
    p_h = (len(huruf) / total * 100) if total else 0.0
    p_a = (len(angka) / total * 100) if total else 0.0
    p_s = (len(simbol) / total * 100) if total else 0.0

    return {
        "input": repr(raw_text),
        "kategori": kategori,
        "huruf": "".join(huruf) if huruf else "-",
        "angka": "".join(angka) if angka else "-",
        "simbol": "".join(simbol) if simbol else "-",
        "p_h": p_h,
        "p_a": p_a,
        "p_s": p_s,
        "komposisi": f"{p_h:.0f}% H | {p_a:.0f}% A | {p_s:.0f}% S",
    }
