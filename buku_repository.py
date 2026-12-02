

from sqlite import Database
from buku import Buku, TERSEDIA, DIPINJAM


class BukuRepository:
    def __init__(self, database: Database):
        self.database = database

    def tambah_buku(self, buku: Buku) -> None:
        with self.database.koneksi() as conn:
            conn.execute("""
                INSERT INTO buku (isbn, judul, penulis, status)
                VALUES (?, ?, ?, ?)
            """, (
                buku.isbn,
                buku.judul,
                buku.penulis,
                buku.status
            ))

    def cari_buku(self, isbn: str):
        with self.database.koneksi() as conn:
            cursor = conn.execute("""
                SELECT isbn, judul, penulis, status
                FROM buku
                WHERE isbn = ?
            """, (isbn,))

            data = cursor.fetchone()

        if data is None:
            return None

        buku = Buku(data[0], data[1], data[2])

        if data[3] == DIPINJAM:
            buku.tandai_dipinjam()

        return buku

    def semua_buku(self) -> list:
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

    def hapus_buku(self, isbn: str) -> bool:
        with self.database.koneksi() as conn:
            cursor = conn.execute("""
                DELETE FROM buku
                WHERE isbn = ?
            """, (isbn,))

            return cursor.rowcount > 0
