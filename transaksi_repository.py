from datetime import date

from kontrak import RepositoriTransaksi
from sqlite import Database
from peminjaman import Peminjaman


class TransaksiRepository(RepositoriTransaksi):
    def __init__(self, database: Database, repo_buku, repo_anggota):
        self.database = database
        self.repo_buku = repo_buku
        self.repo_anggota = repo_anggota

    def simpan(self, transaksi):
        tanggal_pinjam = transaksi.tanggal_pinjam
        tanggal_kembali = transaksi.tanggal_kembali
        jatuh_tempo = transaksi.jatuh_tempo

        if isinstance(tanggal_pinjam, date):
            tanggal_pinjam = tanggal_pinjam.isoformat()

        if isinstance(tanggal_kembali, date):
            tanggal_kembali = tanggal_kembali.isoformat()

        if isinstance(jatuh_tempo, date):
            jatuh_tempo = jatuh_tempo.isoformat()

        with self.database.koneksi() as conn:
            conn.execute(
                """
                INSERT INTO peminjaman (
                    id_transaksi, id_anggota, isbn,
                    tanggal_pinjam, tanggal_kembali, status,
                    jatuh_tempo, denda
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(id_transaksi) DO UPDATE SET
                    id_anggota = excluded.id_anggota,
                    isbn = excluded.isbn,
                    tanggal_pinjam = excluded.tanggal_pinjam,
                    tanggal_kembali = excluded.tanggal_kembali,
                    status = excluded.status,
                    jatuh_tempo = excluded.jatuh_tempo,
                    denda = excluded.denda
                """,
                (
                    transaksi.id_transaksi,
                    transaksi.anggota.id_anggota,
                    transaksi.buku.isbn,
                    tanggal_pinjam,
