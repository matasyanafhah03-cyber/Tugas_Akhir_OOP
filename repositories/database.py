import os
import sqlite3
from contextlib import contextmanager


class Database:
    """Hanya bertugas membuka koneksi SQLite dan menyiapkan tabel (SRP)."""

    def __init__(self, nama_file="data/perpustakaan.db"):
        self.nama_file = nama_file
        folder = os.path.dirname(nama_file)
        if folder:
            os.makedirs(folder, exist_ok=True)
        self._buat_tabel()

    @contextmanager
    def koneksi(self):
        conn = sqlite3.connect(self.nama_file)
        conn.execute("PRAGMA foreign_keys = ON")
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
                    isbn          TEXT PRIMARY KEY,
                    judul         TEXT NOT NULL,
                    penulis       TEXT NOT NULL,
                    stok          INTEGER NOT NULL DEFAULT 1 CHECK (stok >= 1),
                    stok_tersedia INTEGER NOT NULL DEFAULT 1
                                  CHECK (stok_tersedia BETWEEN 0 AND stok)
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS anggota (
                    id_anggota TEXT PRIMARY KEY,
                    nama       TEXT NOT NULL,
                    kontak     TEXT NOT NULL DEFAULT ''
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS peminjaman (
                    id_transaksi    TEXT PRIMARY KEY,
                    id_anggota      TEXT NOT NULL REFERENCES anggota(id_anggota),
                    isbn            TEXT NOT NULL REFERENCES buku(isbn),
                    tanggal_pinjam  TEXT NOT NULL,
                    jatuh_tempo     TEXT NOT NULL,
                    tanggal_kembali TEXT,
                    denda           INTEGER NOT NULL DEFAULT 0,
                    status          TEXT NOT NULL CHECK (status IN ('aktif', 'selesai'))
                )
            """)
