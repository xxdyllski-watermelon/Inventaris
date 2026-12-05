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

## Menjalankan di laptop
```bash
pip install -r requirements.txt
streamlit run app.py
```

pembukaan pertama memuat Python ke browser (±10–30 detik, tergantung koneksi). Setelah itu file di-cache sehingga jauh lebih cepat.
