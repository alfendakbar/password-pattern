# Folder Dataset

Taruh file dataset `10-million-password-list-top-1000000.txt` di dalam folder ini.

File dataset sengaja tidak dimasukkan langsung ke Git (diabaikan di `.gitignore`) karena ukurannya sekitar 8 MB dan berisi 999.998 baris teks.

Kalau belum punya filenya, ambil dari repositori publik SecLists:
https://github.com/danielmiessler/SecLists/blob/master/Passwords/Common-Credentials/10-million-password-list-top-1000000.txt

Setelah file ditaruh di sini, path lengkapnya harus seperti ini:
`data/10-million-password-list-top-1000000.txt`

Kalau file belum ditaruh dan langsung menjalankan `app.py`, tombol Generate Random Password tetap bisa jalan memakai daftar contoh cadangan. Untuk menjalankan ulang `experiment/run_experiment.py`, file dataset asli wajib ada di folder ini.
