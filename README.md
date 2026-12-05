# 📦 Aplikasi Inventaris Barang

Web app inventaris berbasis **Python + Streamlit**, dikembangkan dari materi `app.py` (form, `session_state`, daftar barang, total nilai stok).
Bisa dijalankan di laptop **dan** di-deploy gratis ke **GitHub Pages** tanpa server, berkat [stlite](https://github.com/whitphx/stlite), yaitu Streamlit yang berjalan langsung di browser (Pyodide/WebAssembly).

## Fitur
- **Tambah barang**: nama, kategori, satuan, harga, jumlah, stok minimum, catatan. Ada validasi seperti di materi, dan barang yang sama otomatis digabung stoknya.
- **Daftar**: pencarian, filter kategori, urutan, filter "stok menipis", paginasi (tetap ringan di HP), kartu dengan indikator stok, edit & hapus per barang.
- **Ringkasan**: metrik total, grafik nilai per kategori, 5 barang termahal, daftar perlu restock.
- **Data**: ekspor CSV/JSON, impor CSV/JSON, isi data contoh, hapus semua.
- **Tersimpan otomatis**: di browser (IndexedDB) saat online di GitHub Pages, atau di `data/inventaris.json` saat dijalankan lokal.
- Tema **Material 3** sage yang kalem, animasi halus saat ganti tab/input, responsif mobile & desktop.

## Struktur
```
inventaris-barang/
├── app.py                 # Kode utama Streamlit
├── index.html             # Loader stlite untuk GitHub Pages
├── requirements.txt       # Untuk menjalankan lokal
├── .streamlit/config.toml # Warna tema (lokal)
└── .nojekyll
```

## Menjalankan di laptop
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy ke GitHub Pages
1. Buat repository baru di GitHub, misalnya `inventaris-barang` (Public).
2. Upload semua isi folder ini ke root repository (lewat **Add file → Upload files**, atau `git push`).
3. Buka **Settings → Pages**.
4. Di **Source** pilih **Deploy from a branch**, branch `main`, folder `/ (root)`, lalu **Save**.
5. Tunggu 1–2 menit. Aplikasi bisa dibuka di `https://<username>.github.io/inventaris-barang/`.

> Catatan: pembukaan pertama memuat Python ke browser (±10–30 detik, tergantung koneksi). Setelah itu file di-cache sehingga jauh lebih cepat. Jangan buka `index.html` langsung dengan klik dua kali (`file://`), karena browser memblokir pengambilan `app.py`. Untuk mencoba lokal versi browser, jalankan `python -m http.server` lalu buka `http://localhost:8000`.
