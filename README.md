# Sistem Peminjaman Buku Perpustakaan (v3.0 – Milestone 3)

Aplikasi CLI Python untuk petugas perpustakaan: mengelola katalog buku beserta stok
eksemplarnya, data anggota, peminjaman (dengan validasi), pengembalian (dengan denda
keterlambatan), riwayat, dan transaksi aktif. Data disimpan permanen di SQLite
(`data/perpustakaan.db`). Dibuat dengan OOP dan prinsip SOLID – Kelompok 3 ISP132.

## Kebutuhan
- Python 3.10 atau lebih baru
- Tanpa library eksternal (hanya `sqlite3`, `abc`, `dataclasses`, `datetime`, `unittest` bawaan Python)

## Menjalankan aplikasi
Jalankan dari folder utama proyek:

```bash
python --version
python main.py                         # mode final: data permanen di data/perpustakaan.db
python main.py --kosong                # tanpa data contoh
python main.py --memori                # mode memori seperti M2 (data hilang saat ditutup)
python main.py --tanggal=2026-12-21    # simulasi tanggal hari ini (demo denda)
python main.py --web                   # tampilan web, buka http://localhost:8000 di browser
```

Tampilan web memakai `http.server` bawaan Python, jadi tetap tanpa install apa pun.
Opsi bisa digabung, misalnya `python main.py --web --tanggal=2026-12-21`.
Tekan `Ctrl+C` di terminal untuk menghentikan server web.

Saat pertama dijalankan, `data/perpustakaan.db` dibuat otomatis dan diisi data contoh
(3 buku, 3 anggota). Hapus folder `data/` untuk kembali ke data awal.

Saat mengisi data di menu mana pun, ketik `batal` untuk kembali ke menu utama.

## Menjalankan pengujian

```bash
python -m unittest discover -v         # 50 unit test
```

## Struktur proyek

```text
Tugas_Akhir_OOP/
├── main.py                    # composition root: buat_layanan_sqlite(), buat_layanan_memori()
├── models/                    # entity: buku.py (stok), anggota.py, peminjaman.py (jatuh tempo, denda)
├── aturan/                    # aturan_peminjaman.py (4 aturan), kebijakan_denda.py (M3)
├── repositories/              # kontrak.py, memori.py, database.py (M3), sqlite_repo.py (M3)
├── services/                  # layanan_perpustakaan.py, kontrak_layanan.py (M3, ISP)
├── tampilan/                  # menu_cli.py (batal input), penampil.py, web_server.py + web/index.html (M3)
├── tests/                     # test_models, test_aturan, test_layanan, test_sqlite, test_menu, test_web
└── data/perpustakaan.db       # dibuat otomatis, tidak di-commit
```

## Fitur (menu CLI, juga tersedia di tampilan web)
1. Tambah buku (dengan jumlah eksemplar)  
2. Lihat katalog  
3. Cari buku  
4. Cek ketersediaan (stok di rak / total)  
5. Tambah anggota  
6. Lihat anggota  
7. Pinjam buku – validasi: anggota terdaftar, buku ada, stok tersedia, maksimal 3 pinjaman aktif; jatuh tempo 7 hari  
8. Kembalikan buku – denda Rp1.000 per hari keterlambatan  
9. Riwayat transaksi  
10. Riwayat per anggota  
11. Transaksi aktif  
12. Tambah stok buku  
0. Keluar
