# SPK Prioritas Penerima Bantuan Sosial

Aplikasi Streamlit untuk demonstrasi Sistem Pendukung Keputusan (SPK) dengan metode SAW dan Weighted Product (WP).

## Isi folder
- `app.py` — kode utama aplikasi.
- `requirements.txt` — pustaka Python yang diperlukan.

## Menjalankan di komputer
1. Instal Python 3.10 atau lebih baru.
2. Buka terminal pada folder proyek.
3. (Opsional tetapi disarankan) buat virtual environment:
   - Windows: `py -m venv .venv`
   - Aktifkan: `.venv\\Scripts\\activate`
4. Instal pustaka: `pip install -r requirements.txt`
5. Jalankan: `streamlit run app.py`
6. Browser akan membuka aplikasi secara lokal.

## Catatan
- Aplikasi menyediakan data dummy, tambah/ubah/hapus alternatif, pengaturan bobot dan tipe kriteria, perhitungan SAW dan WP, serta unduhan CSV.
- Skor tiap kriteria memakai rentang 1–5. Susun rubrik penilaian yang objektif sebelum memakai data nyata.
- Hasil hanya rekomendasi urutan prioritas untuk diverifikasi petugas. Jangan menjadikan aplikasi ini satu-satunya dasar penetapan penerima bantuan.
- File CSV disimpan di folder tempat aplikasi dijalankan. Untuk penggunaan banyak petugas atau deployment cloud, diperlukan basis data dan autentikasi.
