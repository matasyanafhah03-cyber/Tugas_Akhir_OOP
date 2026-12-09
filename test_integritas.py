import os
import sqlite3
import tempfile
import unittest
from datetime import date

from main import buat_layanan
from sqlite import Database


class TestIntegritas(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.path = os.path.join(self._tmp.name, "uji.db")
        self.l = buat_layanan(self.path)
        self.l._hari_ini = lambda: date(2026, 12, 1)
        self.l.tambah_buku("978-1", "Python", "Andi", 2)
        self.l.tambah_anggota("A001", "Mata", "")

    def test_pinjam_atomik_stok_kembali_bila_simpan_transaksi_gagal(self):
        def rusak(_transaksi):
            raise RuntimeError("simulasi database error")
        self.l._repo_transaksi.simpan = rusak
        with self.assertRaises(RuntimeError):
            self.l.catat_peminjaman("A001", "978-1")
        buku = buat_layanan(self.path).daftar_buku()[0]
        self.assertEqual(buku.jumlah_tersedia, 2)          # stok tidak berkurang
        self.assertEqual(len(buat_layanan(self.path).riwayat_transaksi()), 0)

    def test_kembali_atomik_bila_simpan_transaksi_gagal(self):
        self.l.catat_peminjaman("A001", "978-1")
        l2 = buat_layanan(self.path)
        l2._hari_ini = lambda: date(2026, 12, 3)

        def rusak(_transaksi):
            raise RuntimeError("simulasi database error")
        l2._repo_transaksi.simpan = rusak
        with self.assertRaises(RuntimeError):
            l2.kembalikan_buku("T001", date(2026, 12, 3))
        l3 = buat_layanan(self.path)
        self.assertEqual(l3.daftar_buku()[0].jumlah_tersedia, 1)   # masih dipinjam
        self.assertEqual(l3.riwayat_transaksi()[0].status, "aktif")

    def test_tanggal_kembali_masa_depan_ditolak(self):
        self.l.catat_peminjaman("A001", "978-1")
        hasil = self.l.kembalikan_buku("T001", date(2026, 12, 2))
        self.assertFalse(hasil.berhasil)
        self.assertIn("melewati hari ini", hasil.pesan)
        self.assertEqual(self.l.daftar_buku()[0].jumlah_tersedia, 1)

    def test_foreign_key_menolak_transaksi_tanpa_buku(self):
        conn = Database(self.path)
        with self.assertRaises(sqlite3.IntegrityError):
            with conn.koneksi() as c:
                c.execute("INSERT INTO peminjaman (id_transaksi, id_anggota, isbn, status) "
                          "VALUES ('T9', 'A001', 'TIDAK-ADA', 'aktif')")

    def test_buku_yang_punya_transaksi_tidak_bisa_dihapus(self):
        self.l.catat_peminjaman("A001", "978-1")
        db = Database(self.path)
        with self.assertRaises(sqlite3.IntegrityError):
            with db.koneksi() as c:
                c.execute("DELETE FROM buku WHERE isbn = '978-1'")


if __name__ == "__main__":
    unittest.main()
