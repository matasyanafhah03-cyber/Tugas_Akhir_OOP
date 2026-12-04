
from kontrak import RepositoriBuku
from sqlite import Database
from buku import Buku, DIPINJAM


class BukuRepository(RepositoriBuku):
    def __init__(self, database: Database):
        self.database = database

    def simpan(self, buku: Buku):
        with self.database.koneksi() as conn:
            conn.execute("""
                INSERT INTO buku (isbn, judul, penulis, status)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(isbn) DO UPDATE SET
                    judul = excluded.judul,
                    penulis = excluded.penulis,
                    status = excluded.status
            """, (
                buku.isbn,
                buku.judul,
                buku.penulis,
                buku.status
            ))

    def cari_isbn(self, isbn: str):
        if not isbn:
            return None

        with self.database.koneksi() as conn:
            cursor = conn.execute("""
                SELECT isbn, judul, penulis, status
                FROM buku
                WHERE isbn = ?
            """, (isbn.strip(),))

            data = cursor.fetchone()

        if data is None:
            return None

        buku = Buku(data[0], data[1], data[2])

        if data[3] == DIPINJAM:
            buku.tandai_dipinjam()

        return buku

    def semua(self):
        with self.database.koneksi() as conn:
            cursor = conn.execute("""
                SELECT isbn, judul, penulis, status
                FROM buku
                ORDER BY judul
            """)

            data_buku = cursor.fetchall()

        daftar_buku = []

        for data in data_buku:
            buku = Buku(data[0], data[1], data[2])

            if data[3] == DIPINJAM:
                buku.tandai_dipinjam()

            daftar_buku.append(buku)

        return daftar_buku
