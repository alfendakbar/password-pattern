"""
Skrip eksperimen lengkap untuk Mini Proyek Pengenalan Pola (Teks).
Menjalankan:
  1. Distribusi pola pada 10.000 password publik SecLists.
  2. Sampel ekstraksi bersih per kategori pola (untuk screenshot laporan).
  3. Uji karakter mirip (O vs 0, l vs 1, Sirilik) dan string kosong.
  4. Eksperimen 4 kombinasi parameter (ASCII vs Unicode, strip whitespace aktif/nonaktif).
  5. Perhitungan Accuracy, Precision, Recall, F1-Score, dan Confusion Matrix.
  6. Error analysis untuk sampel yang gagal.
  7. Penyimpanan otomatis laporan teks dan 2 grafik PNG ke folder experiment/output/.

Cara menjalankan dari root proyek:
    python experiment/run_experiment.py
"""

from __future__ import annotations

import sys
import unicodedata
from collections import Counter
from pathlib import Path

EXP_DIR = Path(__file__).resolve().parent
ROOT_DIR = EXP_DIR.parent
OUTPUT_DIR = EXP_DIR / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from core import (
    KATA_SENSOR,
    analyze_password_pattern,
    classify_single_char,
    find_dataset_path,
)

SAMPEL_N = 10000
LABELS = ["Huruf", "Angka", "Simbol", "Invalid_Kosong", "Invalid_Panjang"]


def build_char_test_set(all_passwords: list[str]) -> list[tuple[str, str, str]]:
    """
    Menyusun 46 sampel uji karakter tunggal:
    - 34 karakter nyata dari dataset password publik
    - 12 edge cases (whitespace, string kosong, multi-karakter, homoglyph, combining char)
    """
    semua_karakter_10k = set("".join(all_passwords[:10000]))
    semua_karakter_full = set("".join(all_passwords[:200000]))

    huruf_prioritas = [
        c for c in ["O", "l", "I", "a", "z", "m", "p", "q", "b", "d", "k", "s"]
        if c in semua_karakter_full
    ]
    angka_nyata = [c for c in "0123456789" if c in semua_karakter_10k]
    simbol_kandidat = [".", "_", "*", "?", "!", "@", "-", "#", "$", "+"]
    simbol_nyata = [c for c in simbol_kandidat if c in semua_karakter_full][:8]

    unicode_nyata = sorted(
        c for c in semua_karakter_full
        if ord(c) > 127 and unicodedata.category(c) in ("Lu", "Ll")
    )[:4]
    if len(unicode_nyata) < 4:
        for fallback in ["é", "ñ", "ü", "ö"]:
            if fallback not in unicode_nyata and len(unicode_nyata) < 4:
                unicode_nyata.append(fallback)

    test_data = []
    for c in huruf_prioritas:
        test_data.append((c, "Huruf", "Dataset Publik (Huruf ASCII)"))
    for c in angka_nyata:
        test_data.append((c, "Angka", "Dataset Publik (Angka ASCII)"))
    for c in simbol_nyata:
        test_data.append((c, "Simbol", "Dataset Publik (Simbol ASCII)"))
    for c in unicode_nyata:
        test_data.append((c, "Huruf", "Dataset Publik / Unicode Non-ASCII"))

    edge_cases = [
        (" O ", "Huruf", "Edge Case: Whitespace + huruf 'O'"),
        ("\t0\n", "Angka", "Edge Case: Tab/Enter + angka '0'"),
        (" @ ", "Simbol", "Edge Case: Whitespace + simbol '@'"),
        ("", "Invalid_Kosong", "Edge Case: String kosong"),
        ("   ", "Invalid_Kosong", "Edge Case: Spasi saja"),
        ("\n\t", "Invalid_Kosong", "Edge Case: Enter & tab saja"),
        ("O0", "Invalid_Panjang", "Edge Case: Multi-karakter mirip 'O0'"),
        ("l1", "Invalid_Panjang", "Edge Case: Multi-karakter mirip 'l1'"),
        ("12", "Invalid_Panjang", "Edge Case: Multi-karakter angka"),
        ("ab", "Invalid_Panjang", "Edge Case: Multi-karakter huruf"),
        ("\u041e", "Huruf", "Edge Case: Homoglyph Sirilik 'О' (mirip 'O')"),
        ("e\u0301", "Huruf", "Edge Case: Combining char NFD ('e' + aksen)"),
    ]
    test_data.extend(edge_cases)
    return test_data


def evaluate_predictions(y_true: list[str], y_pred: list[str], labels=LABELS) -> dict:
    idx = {lbl: i for i, lbl in enumerate(labels)}
    n = len(labels)
    cm = [[0] * n for _ in range(n)]
    for t, p in zip(y_true, y_pred):
        cm[idx[t]][idx[p]] += 1

    total = len(y_true)
    benar = sum(cm[i][i] for i in range(n))
    accuracy = (benar / total) * 100 if total else 0.0

    per_class = []
    for i, lbl in enumerate(labels):
        tp = cm[i][i]
        fp = sum(cm[r][i] for r in range(n) if r != i)
        fn = sum(cm[i][c] for c in range(n) if c != i)
        support = sum(cm[i])
        prec = (tp / (tp + fp) * 100) if (tp + fp) else 0.0
        rec = (tp / (tp + fn) * 100) if (tp + fn) else 0.0
        f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) else 0.0
        per_class.append({
            "kelas": lbl,
            "precision": prec,
            "recall": rec,
            "f1": f1,
            "support": support,
        })

    return {
        "accuracy": accuracy,
        "benar": benar,
        "salah": total - benar,
        "total": total,
        "macro_p": sum(x["precision"] for x in per_class) / len(per_class),
        "macro_r": sum(x["recall"] for x in per_class) / len(per_class),
        "macro_f1": sum(x["f1"] for x in per_class) / len(per_class),
        "per_class": per_class,
        "cm": cm,
    }


def save_plots(counter_pola: Counter, cm: list[list[int]], total_sampel: int):
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        print("[INFO] matplotlib belum terpasang. Lewati pembuatan gambar PNG.")
        return

    # 1. Grafik distribusi password
    kats = [k for k, _ in counter_pola.most_common()]
    vals = [counter_pola[k] for k in kats]

    plt.figure(figsize=(8.5, 4.8))
    bars = plt.bar(
        kats,
        vals,
        color=["#2b5c8f", "#4a90d9", "#7cb342", "#fb8c00", "#e53935"][:len(kats)],
    )
    plt.title(f"Distribusi Pola pada {total_sampel:,} Password Publik (SecLists)")
    plt.ylabel("Jumlah Password")
    plt.xticks(rotation=15, ha="right")
    max_v = max(vals) if vals else 1
    for bar, v in zip(bars, vals):
        plt.text(
            bar.get_x() + bar.get_width() / 2,
            v + max_v * 0.015,
            f"{v:,}\n({v / total_sampel * 100:.2f}%)",
            ha="center",
            va="bottom",
            fontsize=9,
        )
    plt.ylim(0, max_v * 1.18)
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "distribusi_pola_password.png", dpi=150)
    plt.close()

    # 2. Grafik Confusion Matrix
    fig, ax = plt.subplots(figsize=(7.5, 6))
    im = ax.imshow(cm, cmap="Blues")
    ax.set_xticks(range(len(LABELS)))
    ax.set_yticks(range(len(LABELS)))
    ax.set_xticklabels(LABELS, rotation=25, ha="right")
    ax.set_yticklabels(LABELS)
    ax.set_xlabel("Label Prediksi")
    ax.set_ylabel("Label Sebenarnya")
    ax.set_title("Confusion Matrix - Klasifikasi Karakter (Unicode + Strip)")
    max_val = max(max(r) for r in cm) or 1
    for i in range(len(LABELS)):
        for j in range(len(LABELS)):
            warna = "white" if cm[i][j] > max_val / 2 else "black"
            ax.text(j, i, str(cm[i][j]), ha="center", va="center", color=warna, fontweight="bold")
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "confusion_matrix.png", dpi=150)
    plt.close()


def main():
    dataset_path = find_dataset_path()
    if dataset_path is None:
        print("[ERROR] File dataset '10-million-password-list-top-1000000.txt' tidak ditemukan.")
        print("Taruh file tersebut ke dalam folder data/ lalu jalankan ulang skrip ini.")
        sys.exit(1)

    with open(dataset_path, "r", encoding="utf-8", errors="ignore") as f:
        passwords = f.read().splitlines()

    lines_out = []

    def log(text=""):
        print(text)
        lines_out.append(text)

    log(f"[OK] Dataset dimuat dari: {dataset_path}")
    log(f"[OK] Total baris dataset: {len(passwords):,} password")

    # 1. Distribusi 10.000 password dan sampel bersih per kategori
    sampel_passwords = passwords[:SAMPEL_N]
    total_sampel = len(sampel_passwords)
    counter_pola = Counter()
    contoh_bersih = {}

    for pwd in sampel_passwords:
        res = analyze_password_pattern(pwd, strip_whitespace=True, mode="unicode")
        kat = res["kategori"]
        counter_pola[kat] += 1

        if not any(k in pwd.lower() for k in KATA_SENSOR):
            contoh_bersih.setdefault(kat, [])
            if len(contoh_bersih[kat]) < 2:
                contoh_bersih[kat].append(res)

    for pwd in passwords[10000:50000]:
        if all(len(contoh_bersih.get(k, [])) >= 2 for k in ["Campuran dengan Simbol", "Simbol Saja"]):
            break
        if any(k in pwd.lower() for k in KATA_SENSOR):
            continue
        res = analyze_password_pattern(pwd, strip_whitespace=True, mode="unicode")
        kat = res["kategori"]
        if kat in ("Campuran dengan Simbol", "Simbol Saja") and len(contoh_bersih.get(kat, [])) < 2:
            contoh_bersih.setdefault(kat, []).append(res)

    log("\n" + "=" * 96)
    log(f"1. DISTRIBUSI POLA PADA {total_sampel:,} PASSWORD PUBLIK (PURE ASCII/UNICODE)")
    log("=" * 96)
    log(f"{'Kategori Pola':<28} | {'Jumlah':>8} | {'Persentase':>10}")
    log("-" * 54)
    for kat, jml in counter_pola.most_common():
        log(f"{kat:<28} | {jml:>8,} | {jml / total_sampel * 100:>9.2f}%")

    log("\n" + "=" * 96)
    log("2. SAMPEL BERSIH EKSTRAKSI POLA PASSWORD (UNTUK BUKTI VISUAL BAB 4)")
    log("=" * 96)
    log(f"{'Input':<18} | {'Kategori Pola':<25} | {'Huruf':<12} | {'Angka':<10} | {'Simbol':<8} | {'Komposisi'}")
    log("-" * 96)
    for kat in ["Huruf Saja", "Angka Saja", "Campuran (Huruf & Angka)", "Campuran dengan Simbol", "Simbol Saja"]:
        for r in contoh_bersih.get(kat, []):
            log(
                f"{r['input']:<18} | {r['kategori']:<25} | {r['huruf']:<12} | "
                f"{r['angka']:<10} | {r['simbol']:<8} | {r['komposisi']}"
            )

    # 2. Uji khusus karakter mirip (lookalike) dan whitespace
    log("\n" + "=" * 96)
    log("3. UJI KARAKTER TUNGGAL, KARAKTER MIRIP (O vs 0, l vs 1), DAN STRING KOSONG")
    log("=" * 96)
    uji_char = ["O", "0", "l", "1", "I", "@", " A ", "\t7\n", "", "   ", "O0", "\u041e"]
    log(f"{'Input':<10} | {'Kode ASCII/Unicode':<22} | {'Prediksi':<16} | {'Catatan'}")
    log("-" * 96)
    for ch in uji_char:
        r = classify_single_char(ch, strip_whitespace=True, mode="unicode")
        log(f"{r['input']:<10} | {r['kode']:<22} | {r['prediksi']:<16} | {r['catatan']}")

    # 3. Eksperimen 4 kombinasi parameter (Modul 1)
    test_set = build_char_test_set(passwords)
    y_true = [t[1] for t in test_set]

    configs = [
        ("1. ASCII + Tanpa Strip Whitespace", "ascii", False),
        ("2. ASCII + Strip Whitespace", "ascii", True),
        ("3. Unicode + Tanpa Strip Whitespace", "unicode", False),
        ("4. Unicode + Strip Whitespace (Optimal)", "unicode", True),
    ]

    log("\n" + "=" * 96)
    log(f"4. PERBANDINGAN PENGARUH PARAMETER ({len(test_set)} SAMPEL UJI KARAKTER)")
    log("=" * 96)
    log(f"{'Konfigurasi Parameter':<42} | {'Accuracy':>9} | {'Precision':>9} | {'Recall':>9} | {'F1-Score':>9} | {'Gagal':>7}")
    log("-" * 96)

    best_eval = None
    best_preds = None

    for nama, mode, strip_ws in configs:
        preds = [classify_single_char(x[0], strip_whitespace=strip_ws, mode=mode)["prediksi"] for x in test_set]
        ev = evaluate_predictions(y_true, preds)
        log(
            f"{nama:<42} | {ev['accuracy']:>8.2f}% | {ev['macro_p']:>8.2f}% | "
            f"{ev['macro_r']:>8.2f}% | {ev['macro_f1']:>8.2f}% | {ev['salah']:>2}/{ev['total']:<2}"
        )
        if mode == "unicode" and strip_ws:
            best_eval = ev
            best_preds = preds

    # 4. Metrik per kelas dan Confusion Matrix
    log("\n" + "=" * 96)
    log("5. METRIK EVALUASI PER KELAS - KONFIGURASI OPTIMAL (Unicode + Strip Whitespace)")
    log("=" * 96)
    log(f"{'Kelas':<18} | {'Precision':>10} | {'Recall':>10} | {'F1-Score':>10} | {'Support':>8}")
    log("-" * 68)
    for row in best_eval["per_class"]:
        log(f"{row['kelas']:<18} | {row['precision']:>9.2f}% | {row['recall']:>9.2f}% | {row['f1']:>9.2f}% | {row['support']:>8}")
    log("-" * 68)
    log(
        f"{'Macro Average':<18} | {best_eval['macro_p']:>9.2f}% | "
        f"{best_eval['macro_r']:>9.2f}% | {best_eval['macro_f1']:>9.2f}% | {best_eval['total']:>8}"
    )

    log("\nCONFUSION MATRIX (Baris = Label Asli, Kolom = Prediksi):")
    corner = "Asli \\ Pred"
    header = f"{corner:<16} | " + " | ".join(f"{lbl[:10]:>10}" for lbl in LABELS)
    log(header)
    log("-" * len(header))
    for lbl, row_vals in zip(LABELS, best_eval["cm"]):
        log(f"{lbl:<16} | " + " | ".join(f"{v:>10}" for v in row_vals))

    # 5. Error analysis
    log("\n" + "=" * 96)
    log("6. ANALISIS KESALAHAN (ERROR ANALYSIS - SAMPEL GAGAL PADA MODE OPTIMAL)")
    log("=" * 96)
    ada_error = False
    for (raw, truth, sumber), pred in zip(test_set, best_preds):
        if truth != pred:
            ada_error = True
            detail = classify_single_char(raw, strip_whitespace=True, mode="unicode")
            log(f"- Input: {repr(raw)} | Asli: {truth} | Prediksi: {pred} | Kode: {detail['kode']} | Info: {sumber}")
    if not ada_error:
        log("Tidak ada sampel yang gagal pada mode optimal.")

    hasil_txt = OUTPUT_DIR / "hasil_evaluasi.txt"
    hasil_txt.write_text("\n".join(lines_out) + "\n", encoding="utf-8")
    save_plots(counter_pola, best_eval["cm"], total_sampel)

    print(f"\n[OK] Output teks disimpan ke: {hasil_txt}")
    print(f"[OK] Grafik disimpan ke folder: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
