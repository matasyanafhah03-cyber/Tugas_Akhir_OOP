import sqlite3
from contextlib import contextmanager


class Database:
    def __init__(self, nama_file="perpustakaan.db"):
        self.nama_file = nama_file
        self._buat_tabel()

    @contextmanager
    def koneksi(self):
        """Buka koneksi, commit bila sukses, rollback bila error, lalu selalu ditutup."""
        conn = sqlite3.connect(self.nama_file)
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _buat_tabel(self):
        with self.koneksi() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS buku (
                    isbn TEXT PRIMARY KEY,
                    judul TEXT NOT NULL,
                    penulis TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'tersedia'
                )
            """)

            conn.execute("""
                CREATE TABLE IF NOT EXISTS anggota (
                    id_anggota TEXT PRIMARY KEY,
                    nama TEXT NOT NULL,
                    kontak TEXT NOT NULL DEFAULT ''
                )
            """)

            conn.execute("""
                CREATE TABLE IF NOT EXISTS peminjaman (
                    id_transaksi TEXT PRIMARY KEY,
                    id_anggota TEXT NOT NULL,
                    isbn TEXT NOT NULL,
                    tanggal_pinjam TEXT,
                    tanggal_kembali TEXT,
                    status TEXT
                )
            """)

            # Migrasi: database lama belum punya kolom kontak
            kolom = [baris[1] for baris in conn.execute("PRAGMA table_info(anggota)")]
            if "kontak" not in kolom:
                conn.execute(
                    "ALTER TABLE anggota ADD COLUMN kontak TEXT NOT NULL DEFAULT ''"
                )
