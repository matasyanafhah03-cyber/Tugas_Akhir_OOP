import os
import shutil
import tempfile
import unittest
from datetime import date

from main import buat_layanan_memori, buat_layanan_sqlite


class TestSQLite(unittest.TestCase):
    """Data harus tetap ada setelah layanan dibuat ulang (= program dibuka ulang)."""

    def setUp(self):
        self.folder = tempfile.mkdtemp()
        self.path = os.path.join(self.folder, "uji.db")

    def tearDown(self):
        shutil.rmtree(self.folder, ignore_errors=True)

    def buka(self, tanggal=date(2026, 12, 1)):
        return buat_layanan_sqlite(self.path, hari_ini=lambda: tanggal)

    def test_buku_dan_anggota_tersimpan(self):
        l = self.buka()
        l.tambah_buku("978-1", "Python", "Andi", "2")
        l.tambah_anggota("a001", "Mata", "0812")
        l2 = self.buka()
        self.assertEqual([(b.isbn, b.stok) for b in l2.daftar_buku()], [("978-1", 2)])
        anggota = l2.daftar_anggota()[0]
        self.assertEqual((anggota.id_anggota, anggota.kontak), ("A001", "0812"))

    def test_pinjam_setelah_dibuka_ulang_tidak_crash(self):
        # bug versi lama: AnggotaRepository.cari_id() -> TypeError 'kontak'
        self.buka().tambah_anggota("A001", "Mata", "0812")
        l = self.buka()
        l.tambah_buku("978-1", "Python", "Andi")
        self.assertTrue(l.catat_peminjaman("a001", "978-1").berhasil)

    def test_stok_tersimpan_dan_pinjam_ulang_ditolak(self):
        l = self.buka()
        l.tambah_buku("978-1", "Python", "Andi", "1")
        l.tambah_anggota("A001", "Mata", "")
        l.catat_peminjaman("A001", "978-1")
        l2 = self.buka()
        self.assertEqual(l2.daftar_buku()[0].stok_tersedia, 0)
        self.assertEqual(l2.transaksi_aktif()[0].id_transaksi, "T001")
        self.assertFalse(l2.catat_peminjaman("A001", "978-1").berhasil)

    def test_pengembalian_dan_denda_tersimpan(self):
        l = self.buka()
        l.tambah_buku("978-1", "Python", "Andi")
        l.tambah_anggota("A001", "Mata", "")
        l.catat_peminjaman("A001", "978-1")
        self.buka(date(2026, 12, 10)).kembalikan_buku("t001")     # terlambat 2 hari
        l3 = self.buka()
        t = l3.riwayat_transaksi()[0]
        self.assertEqual((t.status, t.tanggal_kembali, t.denda),
                         ("selesai", date(2026, 12, 10), 2000))
        self.assertEqual(l3.daftar_buku()[0].stok_tersedia, 1)
        self.assertFalse(l3.kembalikan_buku("T001").berhasil)       # tidak bisa dua kali

    def test_id_transaksi_berlanjut(self):
        l = self.buka()
        l.tambah_buku("978-1", "Python", "Andi")
        l.tambah_buku("978-2", "OOP", "Budi")
        l.tambah_anggota("A001", "Mata", "")
        l.catat_peminjaman("A001", "978-1")
        self.assertIn("T002", self.buka().catat_peminjaman("A001", "978-2").pesan)

    def test_lsp_memori_dan_sqlite_hasil_sama(self):
        def skenario(l):
            l.tambah_buku("978-1", "Python", "Andi", "1")
            l.tambah_anggota("A001", "Mata", "")
            return (l.catat_peminjaman("A001", "978-1").berhasil,
                    l.catat_peminjaman("A001", "978-1").berhasil,
                    l.catat_peminjaman("A999", "978-1").berhasil,
                    l.kembalikan_buku("T001").berhasil,
                    l.kembalikan_buku("T001").berhasil)
        hari = lambda: date(2026, 12, 1)
        hasil_memori = skenario(buat_layanan_memori(hari_ini=hari))
        hasil_sqlite = skenario(buat_layanan_sqlite(self.path, hari_ini=hari))
        self.assertEqual(hasil_memori, hasil_sqlite)
        self.assertEqual(hasil_sqlite, (True, False, False, True, False))
