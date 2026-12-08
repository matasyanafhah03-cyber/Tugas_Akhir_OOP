import sqlite3
from contextlib import contextmanager


class Database:
    def __init__(self, nama_file="perpustakaan.db"):
        self.nama_file = nama_file
        self._conn_aktif = None   # terisi selama blok transaksi() berjalan
        self._buat_tabel()

    @contextmanager
    def koneksi(self):
        """Buka koneksi, commit bila sukses, rollback bila error, lalu selalu ditutup.
        Bila sedang berada di dalam transaksi(), koneksi yang sama dipakai bersama."""
        if self._conn_aktif is not None:
            yield self._conn_aktif
            return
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

    @contextmanager
    def transaksi(self):
        """Gabungkan beberapa operasi repositori menjadi satu transaksi atomik:
        semuanya tersimpan, atau semuanya dibatalkan bila ada error."""
        if self._conn_aktif is not None:   # sudah di dalam transaksi
            yield
            return
        with self.koneksi() as conn:
            self._conn_aktif = conn
            try:
                yield
            finally:
                self._conn_aktif = None

    @staticmethod
    def _kolom(conn, tabel):
        return [baris[1] for baris in conn.execute(f"PRAGMA table_info({tabel})")]

    def _buat_tabel(self):
        with self.koneksi() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS buku (
                    isbn TEXT PRIMARY KEY,
                    judul TEXT NOT NULL,
                    penulis TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'tersedia',
                    jumlah_total INTEGER NOT NULL DEFAULT 1,
                    jumlah_tersedia INTEGER NOT NULL DEFAULT 1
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
                    status TEXT,
                    jatuh_tempo TEXT,
                    denda INTEGER NOT NULL DEFAULT 0,
                    FOREIGN KEY (id_anggota) REFERENCES anggota(id_anggota),
                    FOREIGN KEY (isbn) REFERENCES buku(isbn)
                )
            """)

            # ---- Migrasi database versi lama ----
            if "kontak" not in self._kolom(conn, "anggota"):
                conn.execute(
                    "ALTER TABLE anggota ADD COLUMN kontak TEXT NOT NULL DEFAULT ''")

            kolom_buku = self._kolom(conn, "buku")
            if "jumlah_total" not in kolom_buku:
                conn.execute(
                    "ALTER TABLE buku ADD COLUMN jumlah_total INTEGER NOT NULL DEFAULT 1")
            if "jumlah_tersedia" not in kolom_buku:
                conn.execute(
                    "ALTER TABLE buku ADD COLUMN jumlah_tersedia INTEGER NOT NULL DEFAULT 1")
                # Versi lama: 1 buku = 1 eksemplar, status 'dipinjam' berarti stok 0
                conn.execute(
                    "UPDATE buku SET jumlah_tersedia = 0 WHERE status = 'dipinjam'")

            kolom_pinjam = self._kolom(conn, "peminjaman")
            if "jatuh_tempo" not in kolom_pinjam:
                conn.execute("ALTER TABLE peminjaman ADD COLUMN jatuh_tempo TEXT")
            if "denda" not in kolom_pinjam:
                conn.execute(
                    "ALTER TABLE peminjaman ADD COLUMN denda INTEGER NOT NULL DEFAULT 0")
