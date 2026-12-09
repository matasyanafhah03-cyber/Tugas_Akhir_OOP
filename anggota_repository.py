from kontrak import RepositoriAnggota
from sqlite import Database
from anggota import Anggota


class AnggotaRepository(RepositoriAnggota):
    def __init__(self, database: Database):
        self.database = database

    def simpan(self, anggota):
        with self.database.koneksi() as conn:
            conn.execute("""
                INSERT INTO anggota (id_anggota, nama, kontak)
                VALUES (?, ?, ?)
                ON CONFLICT(id_anggota) DO UPDATE SET
                    nama = excluded.nama,
                    kontak = excluded.kontak
            """, (anggota.id_anggota, anggota.nama, anggota.kontak))

    def cari_id(self, id_anggota):
        if not id_anggota:
            return None

        with self.database.koneksi() as conn:
            cursor = conn.execute("""
                SELECT id_anggota, nama, kontak
                FROM anggota
                WHERE id_anggota = ?
            """, (id_anggota.strip().upper(),))

            data = cursor.fetchone()

        if data is None:
            return None

        return Anggota(data[0], data[1], data[2])

    def semua(self):
        with self.database.koneksi() as conn:
            cursor = conn.execute("""
                SELECT id_anggota, nama, kontak
                FROM anggota
                ORDER BY id_anggota
            """)

            data_anggota = cursor.fetchall()

        return [Anggota(d[0], d[1], d[2]) for d in data_anggota]
