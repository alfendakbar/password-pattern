# Mini Proyek Pengenalan Pola: Klasifikasi dan Ekstraksi Pola Password (Teks)

Repository ini berisi kode program, hasil pengujian, dan catatan bahan laporan serta PPT untuk Mini Proyek Mata Kuliah Pengenalan Pola (Program Studi Informatika, UTY, Dosen Pengampu: Ledy Elsera Astrianty, S.Kom., M.Kom.).

Buat teman-teman yang kebagian nulis laporan atau bikin slide presentasi, semua angka, tabel, dan grafik sudah dikumpulkan di file ini dan di folder `experiment/output/`. Jadi tidak perlu running ulang dari awal kecuali mau cek sendiri atau ambil screenshot tambahan.

## Isi Folder

```text
mini-proyek-pola-password/
├── app.py                              # Web demo live pakai Streamlit
├── core.py                             # Logika utama (praproses + pembacaan ASCII/Unicode)
├── requirements.txt                    # Library yang perlu di-install
├── .gitignore                          # File/folder yang diabaikan Git
├── README.md                           # Catatan proyek ini (bahan laporan & PPT)
├── data/
│   └── README.md                       # Lokasi taruh file dataset SecLists (.txt)
└── experiment/
    ├── run_experiment.py               # Skrip eksperimen lengkap (4 parameter + grafik)
    └── output/
        ├── hasil_evaluasi.txt          # Log angka hasil pengujian terbaru
        ├── confusion_matrix.png        # Grafik Confusion Matrix (Bab 4 & Slide 5)
        └── distribusi_pola_password.png# Grafik distribusi 10.000 password (Bab 4 & Slide 5)
```

---

## 1. Pendahuluan (Bahan Bab 1 & Slide 2)

### Latar Belakang Masalah
Ada tiga masalah yang mau kami selesaikan di proyek ini:
1. Banyak orang masih memakai password dengan pola yang lemah, misalnya huruf saja (`qwerty`, `dragon`) atau angka saja (`123456`). Sistem validasi butuh cara cepat untuk memisahkan dan mengelompokkan komposisi karakter password.
2. Beberapa karakter kelihatan hampir sama kalau dibaca mata manusia, contohnya huruf kapital `O` dengan angka `0`, atau huruf kecil `l` dengan angka `1` dan huruf `I`. Di kasus tertentu, huruf dari aksara lain seperti Sirilik `О` (`U+041E`) juga bisa menyamar jadi huruf Latin `O`.
3. Input teks dari pengguna sering kotor, misalnya tidak sengaja ketambah spasi di awal/akhir, karakter tab/enter, atau malah dikirim kosong. Kalau tidak dibersihkan di awal, pengecekan panjang karakter bisa salah baca.

### Tujuan Akhir Sistem
- Membaca teks password dan mengelompokkannya ke kategori pola (`Huruf Saja`, `Angka Saja`, `Simbol Saja`, `Campuran (Huruf & Angka)`, `Campuran dengan Simbol`, atau `Kosong`) sekaligus mengekstrak isi huruf, angka, dan simbolnya.
- Memvalidasi input karakter tunggal secara pasti berdasarkan kode numerik ASCII/Unicode, supaya karakter mirip seperti `O` vs `0` dan `l` vs `1` tidak tertukar.
- Mengukur performa sistem pakai Accuracy, Precision, Recall, F1-Score, dan Confusion Matrix, serta mengecek pengaruh perubahan parameter praproses dan standar karakter.

---

## 2. Desain Arsitektur / Alur Sistem (Bahan Bab 2 & Slide 3)

Alur sistemnya mengikuti 4 tahap pengenalan pola dari materi kuliah (Akuisisi Data, Praproses, Ekstraksi Fitur, Klasifikasi), lalu kami sesuaikan ke data teks.

```text
[01. AKUISISI DATA]
  Input string password / karakter tunggal
  (dari dataset SecLists atau ketikan langsung di web demo)
                         │
                         ▼
[02. PRAPROSES]
  - Strip whitespace: hapus spasi, tab (	), dan enter (
) di pinggir teks
  - Cek panjang string:
      * Modul 1 (Karakter Tunggal): 0 -> Invalid_Kosong | >1 -> Invalid_Panjang | 1 -> Lanjut
      * Modul 2 (String Password) : 0 -> Kosong/Whitespace | >=1 -> Lanjut
                         │
          ┌──────────────┴──────────────┐
          ▼                             ▼
[03. EKSTRAKSI FITUR: KODE ASCII / UNICODE]
  Modul 1: baca nilai desimal & hex     Modul 2: iterasi tiap karakter dalam
  karakter lewat ord(ch)                password lalu cek jenisnya via ASCII/Unicode
          │                             │
          ▼                             ▼
[04. KLASIFIKASI & OUTPUT]
  Label kelas karakter tunggal          Kategori pola password + hasil ekstraksi
  (Huruf / Angka / Simbol / Invalid)    huruf, angka, simbol & persentasenya
  + catatan karakter mirip
                         │
                         ▼
[EVALUASI]
  Accuracy, Precision, Recall, F1-Score, Confusion Matrix & uji 4 parameter
```

### Kenapa Memilih Metode Kode ASCII / Unicode Saja?
Di panduan proyek, kita boleh memilih representasi kode ASCII/Unicode atau Regex. Kami memutuskan pakai ASCII/Unicode saja (tanpa Regex) karena dua alasan:
- Satu konsep bisa dipakai di dua modul sekaligus. Di komputer, setiap karakter disimpan sebagai angka, misalnya `0` sampai `9` punya kode desimal 48-57, `A` sampai `Z` di 65-90, dan `a` sampai `z` di 97-122. Jadi perbedaan `O` (Dec 79) dan `0` (Dec 48) bisa dibuktikan langsung tanpa menebak bentuk visual.
- Kodenya ringan, gampang dijelaskan semua anggota kelompok pas presentasi, dan tidak perlu melatih model machine learning untuk teks yang sudah berformat digital.

---

## 3. Dataset / Sumber Data (Bahan Bab 2 & Slide 4)

- Sumber: dataset publik **(Common Credentials)**, file `10-million-password-list.txt`.
- Tautan publik: https://github.com/Tok3n-git/Wordlists/blob/main/10-million-password-list-top-1000000.txt
- Format dan ukuran asli: file teks `.txt` (UTF-8, 1 password per baris) dengan total **999.998 baris**.

Jumlah sampel yang dipakai di pengujian dibagi dua:
1. **10.000 password teratas** untuk pengujian Modul 2 (analisis sebaran pola huruf, angka, dan simbol).
2. **46 sampel karakter tunggal** untuk pengujian Modul 1 dan perhitungan metrik evaluasi, terdiri dari 34 karakter unik dari dataset asli (12 huruf ASCII termasuk `O`, `l`, `I`, 10 angka `0-9`, 8 simbol ASCII, dan 4 huruf non-ASCII) ditambah 12 edge cases (3 input berspasi/tab/enter, 3 string kosong/spasi, 4 input multi-karakter seperti `'O0'` dan `'l1'`, 1 homoglyph Sirilik `О`, serta 1 combining character `e\u0301`).

---

## 4. Hasil Pengujian dan Evaluasi (Bahan Bab 4, Bab 5 & Slide 5)

### A. Distribusi Pola pada 10.000 Password Publik (Modul 2)

File grafik siap pakai ada di `experiment/output/distribusi_pola_password.png`.

| Kategori Pola Password | Jumlah | Persentase |
| :--- | ---: | ---: |
| Huruf Saja | 7.176 | 71,76% |
| Angka Saja | 1.982 | 19,82% |
| Campuran (Huruf & Angka) | 830 | 8,30% |
| Campuran dengan Simbol | 8 | 0,08% |
| Simbol Saja | 4 | 0,04% |
| **Total** | **10.000** | **100,00%** |

Dari 10.000 password paling umum, 91,58% cuma pakai satu jenis karakter saja (huruf saja atau angka saja). Yang memakai simbol tidak sampai 1%.

Contoh sampel ekstraksi bersih per kategori (sudah disaring dari kata kasar khusus untuk tampilan laporan):

| Input | Kategori Pola | Ekstraksi Huruf | Ekstraksi Angka | Ekstraksi Simbol | Komposisi |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `'qwerty'` | Huruf Saja | `qwerty` | `-` | `-` | 100% H \| 0% A \| 0% S |
| `'dragon'` | Huruf Saja | `dragon` | `-` | `-` | 100% H \| 0% A \| 0% S |
| `'123456'` | Angka Saja | `-` | `123456` | `-` | 0% H \| 100% A \| 0% S |
| `'12345678'` | Angka Saja | `-` | `12345678` | `-` | 0% H \| 100% A \| 0% S |
| `'abc123'` | Campuran (Huruf & Angka) | `abc` | `123` | `-` | 50% H \| 50% A \| 0% S |
| `'1qaz2wsx'` | Campuran (Huruf & Angka) | `qazwsx` | `12` | `-` | 75% H \| 25% A \| 0% S |
| `'0.0.000'` | Campuran dengan Simbol | `-` | `00000` | `..` | 0% H \| 71% A \| 29% S |
| `'0.0.0.000'` | Campuran dengan Simbol | `-` | `000000` | `...` | 0% H \| 67% A \| 33% S |
| `'*****'` | Simbol Saja | `-` | `-` | `*****` | 0% H \| 0% A \| 100% S |
| `'??????'` | Simbol Saja | `-` | `-` | `??????` | 0% H \| 0% A \| 100% S |

### B. Perbandingan 4 Kombinasi Parameter (46 Sampel Uji)

| Konfigurasi Parameter | Accuracy | Precision | Recall | F1-Score | Gagal |
| :--- | ---: | ---: | ---: | ---: | ---: |
| 1. ASCII + Tanpa Strip Whitespace | 76,09% | 80,31% | 75,26% | 70,51% | 11/46 |
| 2. ASCII + Strip Whitespace | 86,96% | 88,86% | 93,68% | 89,68% | 6/46 |
| 3. Unicode + Tanpa Strip Whitespace | 86,96% | 88,00% | 80,52% | 78,19% | 6/46 |
| **4. Unicode + Strip Whitespace (Dipakai)** | **97,83%** | **96,00%** | **98,95%** | **97,24%** | **1/46** |

Pengaruh parameternya kelihatan langsung dari tabel di atas:
- Mematikan `strip_whitespace` menurunkan akurasi sebesar 10,87% karena input yang sebenarnya satu karakter tapi diapit spasi/tab (`' O '`, `'\t0\n'`, `' @ '`) dan string spasi murni (`'   '`, `'\n\t'`) dianggap panjangnya lebih dari 1, lalu masuk ke `Invalid_Panjang`.
- Memakai mode `ASCII` ketat juga menurunkan akurasi 10,87% karena 5 huruf non-ASCII (4 huruf beraksen dari dataset + 1 huruf Sirilik `О`) kodenya di atas 127 sehingga salah jatuh ke kelas `Simbol`.

### C. Metrik Per Kelas dan Confusion Matrix (Mode Optimal)

File gambar Confusion Matrix ada di `experiment/output/confusion_matrix.png`.

| Kelas | Precision | Recall | F1-Score | Support |
| :--- | ---: | ---: | ---: | ---: |
| Huruf | 100,00% | 94,74% | 97,30% | 19 |
| Angka | 100,00% | 100,00% | 100,00% | 11 |
| Simbol | 100,00% | 100,00% | 100,00% | 9 |
| Invalid_Kosong | 100,00% | 100,00% | 100,00% | 3 |
| Invalid_Panjang | 80,00% | 100,00% | 88,89% | 4 |
| **Macro Average** | **96,00%** | **98,95%** | **97,24%** | **46** |

### D. Perbandingan Input vs Prediksi pada Edge Cases

| Input | Kode ASCII / Unicode | Label Asli | Prediksi Sistem | Status |
| :--- | :--- | :--- | :--- | :---: |
| `'O'` | `Dec: 79 \| U+004F` | Huruf | Huruf | Benar |
| `'0'` | `Dec: 48 \| U+0030` | Angka | Angka | Benar |
| `'l'` | `Dec: 108 \| U+006C` | Huruf | Huruf | Benar |
| `'1'` | `Dec: 49 \| U+0031` | Angka | Angka | Benar |
| `'I'` | `Dec: 73 \| U+0049` | Huruf | Huruf | Benar |
| `' A '` | `Dec: 65 \| U+0041` | Huruf | Huruf | Benar |
| `'\t7\n'` | `Dec: 55 \| U+0037` | Angka | Angka | Benar |
| `''` | `-` | Invalid_Kosong | Invalid_Kosong | Benar |
| `'   '` | `-` | Invalid_Kosong | Invalid_Kosong | Benar |
| `'O0'` | `U+004F, U+0030` | Invalid_Panjang | Invalid_Panjang | Benar |
| `'\u041e'` (Sirilik `О`) | `Dec: 1054 \| U+041E` | Huruf | Huruf | Benar |
| `'e\u0301'` (NFD `é`) | `U+0065, U+0301` | Huruf | Invalid_Panjang | **Salah** |

### E. Analisis Kesalahan (Bahan Bab 5 & Saran Bab 6)
Satu-satunya sampel yang gagal di konfigurasi terbaik adalah `'e\u0301'`. Di layar teks ini kelihatan seperti satu huruf `'é'`, tapi di memori komputer (format Unicode NFD) isinya dua code point terpisah: huruf `e` (`U+0065`) dan tanda aksen penggabung (`U+0301`). Fungsi `len()` di Python menghitung jumlah code point, jadi panjangnya terbaca 2 dan langsung ditolak ke kelas `Invalid_Panjang`.

Perbaikannya untuk pengembangan ke depan (bisa dimasukkan ke Saran Bab 6) cukup dengan menambahkan normalisasi Unicode `unicodedata.normalize("NFC", teks)` sebelum cek panjang, supaya dua code point tersebut digabung dulu jadi satu karakter tunggal (`U+00E9`).

---

## 5. Cara Menjalankan di Lokal (Laptop / Antigravity)

1. Install dependensi:
   ```bash
   pip install -r requirements.txt
   ```
2. Taruh file dataset `10-million-password-list-top-1000000.txt` ke dalam folder `data/`.
3. Jalankan ulang eksperimen (opsional, karena hasilnya sudah ada di `experiment/output/`):
   ```bash
   python experiment/run_experiment.py
   ```
4. Jalankan web antarmuka untuk demo live di kelas:
   ```bash
   streamlit run app.py
   ```

### Skenario Demo Live (Slide 6)
Pas maju presentasi, buka aplikasi Streamlit lalu uji berurutan 4 hal ini biar semua poin rubrik kelihatan:
1. Klik **Generate Random Password** 2-3 kali lalu klik **Cek Pola** untuk menunjukkan ekstraksi huruf, angka, dan simbol dari dataset nyata.
2. Buka **Sampel Cepat Edge Cases**, klik `'O'` lalu `'0'` (atau `'l'` dan `'1'`) supaya dosen melihat perbedaan kode desimal `Dec: 79` vs `Dec: 48`.
3. Klik `' O '` dan **Kosong** (`'   '`) untuk membuktikan praproses whitespace dan penanganan string kosong tidak bikin program error.
4. Klik **Sirilik `'О'`** atau **Combining `'é'` (NFD)** untuk menunjukkan langsung kasus unik dan error analysis yang dibahas di laporan.
