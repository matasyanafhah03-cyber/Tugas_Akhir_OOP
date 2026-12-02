
import sqlite3


class Database:
    def __init__(self, nama_file="perpustakaan.db"):
        self.nama_file = nama_file
        self._buat_tabel()

    def koneksi(self):
        return sqlite3.connect(self.nama_file)

    def _buat_tabel(self):
        with self.koneksi() as conn:
            cursor = conn.cursor()

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS buku (
                    isbn TEXT PRIMARY KEY,
                    judul TEXT NOT NULL,
                    penulis TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'tersedia'
                )
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS anggota (
                    id_anggota TEXT PRIMARY KEY,
                    nama TEXT NOT NULL
                )
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS peminjaman (
                    id_transaksi TEXT PRIMARY KEY,
                    id_anggota TEXT NOT NULL,
                    isbn TEXT NOT NULL,
                    tanggal_pinjam TEXT,
                    tanggal_kembali TEXT,
                    status TEXT
                )
            """)
