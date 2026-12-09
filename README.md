# Sistem Peminjaman Buku Perpustakaan

Aplikasi CLI Python untuk pengelolaan katalog buku (beserta stok), anggota, peminjaman, pengembalian, denda keterlambatan, dan riwayat transaksi. Proyek menggunakan OOP dan prinsip SOLID sesuai rancangan Milestone 2 Kelompok 3. Data disimpan permanen di database SQLite (`perpustakaan.db`).

## Kebutuhan
- Python 3.10 atau lebih baru
- Tidak membutuhkan library eksternal (`sqlite3` sudah bawaan Python)

## Menjalankan aplikasi
Dari folder utama proyek:

```bash
python --version
python main.py
```

Mode tanpa data contoh:

```bash
python main.py --kosong
```

File `perpustakaan.db` dibuat otomatis saat program pertama kali dijalankan. Database dari versi sebelumnya (tanpa kolom stok dan denda) akan dimigrasi otomatis tanpa menghapus data.

## Menjalankan pengujian

```bash
python -m unittest discover -v
```

Setiap tes memakai database sementara, jadi `perpustakaan.db` tidak ikut berubah.

## Struktur proyek

```text
Tugas_Akhir_OOP/
├── main.py                    # titik masuk, merakit semua objek
├── buku.py                    # model Buku (dengan stok eksemplar)
├── anggota.py                 # model Anggota
├── peminjaman.py              # model Peminjaman (jatuh tempo & denda)
├── denda.py                   # KebijakanDenda (abstrak) & DendaPerHari
├── aturan_peminjaman.py       # aturan validasi peminjaman
├── kontrak.py                 # interface repositori (ABC)
├── memori.py                  # repositori di memori (dipakai untuk tes)
├── sqlite.py                  # koneksi, transaksi atomik, pembuatan/migrasi tabel
├── buku_repository.py         # repositori SQLite untuk buku
├── anggota_repository.py      # repositori SQLite untuk anggota
├── transaksi_repository.py    # repositori SQLite untuk transaksi
├── layanan_perpustakaan.py    # logika bisnis (service)
├── penampil.py                # tampilan ke konsol
├── menu_cli.py                # menu interaktif
├── test_models.py
├── test_aturan.py
├── test_layanan.py
├── test_sqlite.py
├── test_stok_denda.py
├── test_menu.py
├── test_integritas.py         # tes atomik, foreign key, validasi tanggal
└── HASIL_UJI.txt              # hasil `python -m unittest discover -v`
```

## Fitur
1. Tambah buku (beserta jumlah eksemplar)
2. Lihat katalog (menampilkan stok tersedia/total)
3. Cari buku
4. Cek ketersediaan (berapa eksemplar yang masih tersedia)
5. Tambah anggota
6. Lihat anggota
7. Pinjam buku (validasi anggota, buku, stok, dan batas maksimal tiga pinjaman aktif)
8. Kembalikan buku (denda dihitung otomatis bila terlambat)
9. Riwayat transaksi
10. Riwayat transaksi per anggota
11. Tambah stok buku
12. Cek denda (semua anggota atau per anggota, termasuk denda berjalan untuk buku yang belum dikembalikan)

## Stok buku
Satu ISBN bisa memiliki beberapa eksemplar. Setiap peminjaman mengurangi stok tersedia sebanyak 1 dan setiap pengembalian menambahkannya kembali. Peminjaman ditolak bila stok tersedia sudah 0. Untuk menambah eksemplar buku yang sudah terdaftar, gunakan menu 11.

## Denda
- Lama pinjam: 7 hari sejak tanggal pinjam (jatuh tempo tercatat di setiap transaksi).
- Denda: Rp1.000 per hari keterlambatan, dihitung saat buku dikembalikan dan disimpan di database.
- Saat pengembalian, tanggal kembali boleh dikosongkan (berarti hari ini) atau diisi manual dengan format `YYYY-MM-DD`.
- Tanggal kembali tidak boleh melewati hari ini (ditolak oleh sistem).
- Aturan denda ada di kelas `DendaPerHari` yang mengimplementasikan `KebijakanDenda`. Lama pinjam dan tarif bisa diubah, atau kebijakan baru bisa dibuat, tanpa mengubah `LayananPerpustakaan` (prinsip Open/Closed dan Dependency Inversion).

## Integritas data
- Peminjaman dan pengembalian disimpan dalam satu transaksi database (`Database.transaksi()`): stok buku dan catatan transaksi tersimpan bersamaan atau dibatalkan bersamaan.
- Tabel `peminjaman` memakai FOREIGN KEY ke `buku` dan `anggota` (`PRAGMA foreign_keys = ON`). Database lama yang dibuat sebelum versi ini tidak mendapat constraint tersebut; hapus `perpustakaan.db` jika ingin membuat ulang.

## Membatalkan input
Setelah memilih menu, pengguna tidak harus menyelesaikan semua isian. Pada isian apa pun, pengguna bisa:
- mengetik `0` atau `batal`, atau
- menekan `Ctrl+C`

untuk langsung kembali ke menu utama tanpa menyimpan apa pun. Input angka dan tanggal yang salah format akan diminta ulang, tidak membuat program berhenti. Di menu utama, pilih `0` (atau tekan `Ctrl+C`) untuk keluar dari program.
