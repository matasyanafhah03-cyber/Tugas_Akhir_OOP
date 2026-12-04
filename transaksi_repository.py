
from datetime import date

from kontrak import RepositoriTransaksi
from sqlite import Database
from peminjaman import Peminjaman


class TransaksiRepository(RepositoriTransaksi):
    def __init__(self, database, repo_buku, repo_anggota):
        self.database = database
        self.repo_buku = repo_buku
        self.repo_anggota = repo_anggota

    def simpan(self, transaksi):
        tanggal_pinjam = transaksi.tanggal_pinjam
        tanggal_kembali = transaksi.tanggal_kembali

        if isinstance(tanggal_pinjam, date):
            tanggal_pinjam = tanggal_pinjam.isoformat()

        if isinstance(tanggal_kembali, date):
            tanggal_kembali = tanggal_kembali.isoformat()

        with self.database.koneksi() as conn:
            conn.execute(
                """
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
                """,
                (
                    transaksi.id_transaksi,
                    transaksi.anggota.id_anggota,
                    transaksi.buku.isbn,
                    tanggal_pinjam,
                    tanggal_kembali,
                    transaksi.status
                )
            )

    def cari_id(self, id_transaksi):
        with self.database.koneksi() as conn:
            cursor = conn.execute(
                """
                SELECT id_transaksi, id_anggota, isbn,
                       tanggal_pinjam, tanggal_kembali, status
                FROM peminjaman
                WHERE id_transaksi = ?
                """,
                (id_transaksi,)
            )
            data = cursor.fetchone()

        if data is None:
            return None

        return self._buat_transaksi(data)

    def semua(self):
        with self.database.koneksi() as conn:
            cursor = conn.execute(
                """
                SELECT id_transaksi, id_anggota, isbn,
                       tanggal_pinjam, tanggal_kembali, status
                FROM peminjaman
                """
            )
            data_transaksi = cursor.fetchall()

        return [
            self._buat_transaksi(data)
            for data in data_transaksi
        ]

    def _buat_transaksi(self, data):
        id_transaksi, id_anggota, isbn, tanggal_pinjam, tanggal_kembali, status = data

        buku = self.repo_buku.cari_isbn(isbn)
        anggota = self.repo_anggota.cari_id(id_anggota)

        if buku is None or anggota is None:
            return None

        if tanggal_pinjam:
            tanggal_pinjam = date.fromisoformat(tanggal_pinjam)

        transaksi = Peminjaman(
            id_transaksi,
            buku,
            anggota,
            tanggal_pinjam
        )

        if status == Peminjaman.SELESAI:
            if tanggal_kembali:
                tanggal_kembali = date.fromisoformat(tanggal_kembali)

            transaksi.proses_pengembalian(tanggal_kembali)
        else:
            transaksi.proses_peminjaman()

        return transaksi
