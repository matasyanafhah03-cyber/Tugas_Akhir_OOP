import unittest
from datetime import date

from models.anggota import Anggota
from models.buku import Buku, TERSEDIA, HABIS
from models.peminjaman import Peminjaman


class TestModels(unittest.TestCase):
    # ---- tes M2 (regresi) ----
    def test_buku_baru_tersedia(self):
        self.assertEqual(Buku("1", "Judul", "Penulis").status, TERSEDIA)

    def test_status_tidak_bisa_diubah_langsung(self):
        b = Buku("1", "Judul", "Penulis")
        with self.assertRaises(AttributeError):
            b.status = "hilang"

    def test_isbn_kosong_ditolak(self):
        with self.assertRaises(ValueError):
            Buku(" ", "Judul", "Penulis")

    def test_siklus_peminjaman_pengembalian(self):
        b = Buku("1", "Judul", "Penulis"); a = Anggota("A1", "Nama", "")
        p = Peminjaman("t001", b, a, date(2026, 1, 1)); p.proses_peminjaman()
        self.assertEqual(b.status, HABIS)
        p.proses_pengembalian(date(2026, 1, 2))
        self.assertEqual(p.status, Peminjaman.SELESAI)
        self.assertTrue(b.tersedia())

    # ---- tes baru M3 ----
    def test_stok_berkurang_dan_bertambah(self):
        b = Buku("1", "Judul", "Penulis", stok=2)
        b.tandai_dipinjam()
        self.assertEqual((b.stok_tersedia, b.status), (1, TERSEDIA))
        b.tandai_dipinjam()
        self.assertEqual((b.stok_tersedia, b.status), (0, HABIS))
        with self.assertRaises(ValueError):
            b.tandai_dipinjam()
        b.tandai_tersedia()
        self.assertEqual(b.stok_tersedia, 1)

    def test_stok_tidak_valid_ditolak(self):
        with self.assertRaises(ValueError):
            Buku("1", "Judul", "Penulis", stok=0)
        with self.assertRaises(ValueError):
            Buku("1", "Judul", "Penulis", stok=2, stok_tersedia=3)
        with self.assertRaises(ValueError):
            Buku("1", "Judul", "Penulis").tambah_stok(0)

    def test_stok_tidak_bisa_diubah_langsung(self):
        b = Buku("1", "Judul", "Penulis", stok=2)
        with self.assertRaises(AttributeError):
            b.stok_tersedia = 99

    def test_jatuh_tempo_dan_hari_terlambat(self):
        p = Peminjaman("T1", Buku("1", "J", "P"), Anggota("A1", "N"), date(2026, 12, 1), 7)
        self.assertEqual(p.jatuh_tempo, date(2026, 12, 8))
        self.assertEqual(p.hari_terlambat(date(2026, 12, 8)), 0)
        self.assertEqual(p.hari_terlambat(date(2026, 12, 11)), 3)

    def test_pulihkan_status_tidak_dikenal_ditolak(self):
        with self.assertRaises(ValueError):
            Peminjaman.pulihkan("T1", Buku("1", "J", "P"), Anggota("A1", "N"),
                                date(2026, 1, 1), date(2026, 1, 8), "hilang")

    def test_pulihkan_tidak_mengubah_stok(self):
        b = Buku("1", "J", "P", stok=2, stok_tersedia=1)
        Peminjaman.pulihkan("T1", b, Anggota("A1", "N"), date(2026, 1, 1),
                            date(2026, 1, 8), Peminjaman.AKTIF)
        self.assertEqual(b.stok_tersedia, 1)
