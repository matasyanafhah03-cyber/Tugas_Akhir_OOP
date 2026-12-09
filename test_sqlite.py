import os
import sqlite3
import tempfile
import unittest
from datetime import date

from main import buat_layanan


class TestSQLitePermanen(unittest.TestCase):
    """Membuktikan data tetap ada setelah program 'ditutup dan dibuka ulang'."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.path = os.path.join(self._tmp.name, "uji.db")

    def buka(self):
        return buat_layanan(self.path)

    def test_data_tetap_ada_setelah_dibuka_ulang(self):
        l1 = self.buka()
        l1.tambah_buku("978-1", "Python", "Andi")
        l1.tambah_anggota("A001", "Mata", "0812-1")
        l2 = self.buka()
        self.assertEqual(len(l2.daftar_buku()), 1)
        self.assertEqual(l2.daftar_anggota()[0].kontak, "0812-1")

    def test_status_dipinjam_dan_transaksi_aktif_tersimpan(self):
        l1 = self.buka()
        l1.tambah_buku("978-1", "Python", "Andi")
        l1.tambah_anggota("A001", "Mata", "")
        self.assertTrue(l1.catat_peminjaman("A001", "978-1").berhasil)
        l2 = self.buka()
        self.assertEqual(l2.daftar_buku()[0].status, "dipinjam")
        riwayat = l2.riwayat_transaksi()
        self.assertEqual(len(riwayat), 1)
        self.assertEqual(riwayat[0].id_transaksi, "T001")
        self.assertEqual(riwayat[0].status, "aktif")

    def test_pinjam_ulang_setelah_dibuka_ulang_ditolak(self):
        l1 = self.buka()
        l1.tambah_buku("978-1", "Python", "Andi")
        l1.tambah_anggota("A001", "Mata", "")
        l1.catat_peminjaman("A001", "978-1")
        l2 = self.buka()
        self.assertFalse(l2.catat_peminjaman("A001", "978-1").berhasil)

    def test_pengembalian_tersimpan_setelah_dibuka_ulang(self):
        l1 = self.buka()
        l1.tambah_buku("978-1", "Python", "Andi")
        l1.tambah_anggota("A001", "Mata", "")
        l1.catat_peminjaman("A001", "978-1")
        l2 = self.buka()
        self.assertTrue(l2.kembalikan_buku("t001").berhasil)
        l3 = self.buka()
        self.assertEqual(l3.daftar_buku()[0].status, "tersedia")
        t = l3.riwayat_transaksi()[0]
        self.assertEqual(t.status, "selesai")
        self.assertIsInstance(t.tanggal_kembali, date)
        self.assertFalse(l3.kembalikan_buku("T001").berhasil)

    def test_id_transaksi_berlanjut(self):
        l1 = self.buka()
        l1.tambah_buku("978-1", "Python", "Andi")
        l1.tambah_buku("978-2", "OOP", "Budi")
        l1.tambah_anggota("A001", "Mata", "")
        l1.catat_peminjaman("A001", "978-1")
        l2 = self.buka()
        h = l2.catat_peminjaman("A001", "978-2")
        self.assertEqual(h.data.id_transaksi, "T002")

    def test_database_lama_tanpa_kolom_kontak_dimigrasi(self):
        conn = sqlite3.connect(self.path)
        conn.execute("CREATE TABLE anggota (id_anggota TEXT PRIMARY KEY, nama TEXT NOT NULL)")
        conn.execute("INSERT INTO anggota VALUES ('A001', 'Lama')")
        conn.commit()
        conn.close()
        l = self.buka()
        self.assertEqual(l.daftar_anggota()[0].nama, "Lama")
        self.assertEqual(l.daftar_anggota()[0].kontak, "")


if __name__ == "__main__":
    unittest.main()
