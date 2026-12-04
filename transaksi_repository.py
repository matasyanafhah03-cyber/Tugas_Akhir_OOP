
from kontrak import RepositoriTransaksi
from sqlite import Database
from peminjaman import Peminjaman


class TransaksiRepository(RepositoriTransaksi):
    def __init__(self, database: Database):
        self.database = database

    def simpan(self, transaksi: Peminjaman):
        with self.database.koneksi() as conn:
            conn.execute("""
                INSERT INTO peminjaman (
                    id_transaksi,
                    id_anggota,
                    isbn,
                    tanggal_pinjam,
                    tanggal_kembali,
                    status
                )
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(id_transaksi) DO UPDATE SET
                    id_anggota = excluded.id_anggota,
                    isbn = excluded.isbn,
                    tanggal_pinjam = excluded.tanggal_pinjam,
                    tanggal_kembali = excluded.tanggal_kembali,
                    status = excluded.status
            """, (
                transaksi.id_transaksi,
                transaksi.anggota.id_anggota,
                transaksi.buku.isbn,
                transaksi.tanggal_pinjam.isoformat(),
                transaksi.tanggal_kembali.isoformat()
                if transaksi.tanggal_kembali else None,
                transaksi.status
            ))

    def cari_id(self, id_transaksi: str):
        if not id_transaksi:
            return None

        with self.database.koneksi() as conn:
            cursor = conn.execute("""
                SELECT id_transaksi, id_anggota, isbn,
                       tanggal_pinjam, tanggal_kembali, status
                FROM peminjaman
                WHERE id_transaksi = ?
            """, (id_transaksi.strip().upper(),))

            data = cursor.fetchone()

        if data is None:
            return None

        return self._buat_transaksi(data)

    def semua(self):
        with self.database.koneksi() as conn:
            cursor = conn.execute("""
                SELECT id_transaksi, id_anggota, isbn,
                       tanggal_pinjam, tanggal_kembali, status
                FROM peminjaman
                ORDER BY id_transaksi
            """)

            data_transaksi = cursor.fetchall()

        return [
            self._buat_transaksi(data)
            for data in data_transaksi
        ]

    def _buat_transaksi(self, data):
        from datetime import date
        from buku_repository import BukuRepository
        from anggota_repository import AnggotaRepository

        repo_buku = BukuRepository(self.database)
        repo_anggota = AnggotaRepository(self.database)

        buku = repo_buku.cari_isbn(data[2])
        anggota = repo_anggota.cari_id(data[1])

        if buku is None or anggota is None:
            return None

        tanggal_pinjam = date.fromisoformat(data[3])
        transaksi = Peminjaman(
            data[0], buku, anggota, tanggal_pinjam
        )

        if data[5] == Peminjaman.SELESAI:
            tanggal_kembali = date.fromisoformat(data[4])
            transaksi.proses_pengembalian(tanggal_kembali)

        return transaksi
