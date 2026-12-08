from kontrak import RepositoriAnggota
from sqlite import Database
from anggota import Anggota


class AnggotaRepository(RepositoriAnggota):
    def __init__(self, database: Database):
        self.database = database

    def simpan(self, anggota):
        with self.database.koneksi() as conn:
            conn.execute(
                """
                INSERT INTO anggota (id_anggota, nama)
                VALUES (?, ?)
                ON CONFLICT(id_anggota) DO UPDATE SET
                    nama = excluded.nama
                """,
                (anggota.id_anggota, anggota.nama)
            )

    def cari_id(self, id_anggota):
        with self.database.koneksi() as conn:
            cursor = conn.execute(
                """
                SELECT id_anggota, nama
                FROM anggota
                WHERE id_anggota = ?
                """,
                (id_anggota,)
            )

            data = cursor.fetchone()

        if data is None:
            return None

        return Anggota(data[0], data[1])

    def semua(self):
        with self.database.koneksi() as conn:
            cursor = conn.execute(
                """
                SELECT id_anggota, nama
                FROM anggota
                ORDER BY nama
                """
            )

            data_anggota = cursor.fetchall()

        return [
            Anggota(data[0], data[1])
            for data in data_anggota
        ]
