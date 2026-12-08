from kontrak import RepositoriBuku
from sqlite import Database
from buku import Buku


class BukuRepository(RepositoriBuku):
    _KOLOM = "isbn, judul, penulis, jumlah_total, jumlah_tersedia"

    def __init__(self, database: Database):
        self.database = database

    def simpan(self, buku: Buku):
        with self.database.koneksi() as conn:
            conn.execute("""
                INSERT INTO buku (isbn, judul, penulis, status, jumlah_total, jumlah_tersedia)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(isbn) DO UPDATE SET
                    judul = excluded.judul,
                    penulis = excluded.penulis,
                    status = excluded.status,
                    jumlah_total = excluded.jumlah_total,
                    jumlah_tersedia = excluded.jumlah_tersedia
            """, (buku.isbn, buku.judul, buku.penulis, buku.status,
                  buku.jumlah_total, buku.jumlah_tersedia))

    def cari_isbn(self, isbn: str):
        if not isbn:
            return None
        with self.database.koneksi() as conn:
            data = conn.execute(f"SELECT {self._KOLOM} FROM buku WHERE isbn = ?",
                                (isbn.strip(),)).fetchone()
        return None if data is None else Buku.pulihkan(*data)

    def semua(self):
        with self.database.koneksi() as conn:
            data = conn.execute(f"SELECT {self._KOLOM} FROM buku ORDER BY judul").fetchall()
        return [Buku.pulihkan(*d) for d in data]
