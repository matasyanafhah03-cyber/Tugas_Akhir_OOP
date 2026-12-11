import unittest
from datetime import date

from aturan.aturan_peminjaman import (AturanAnggotaTerdaftar, AturanBatasPinjam,
                                      AturanBukuDitemukan, AturanBukuTersedia)
from aturan.kebijakan_denda import DendaPerHari, KebijakanDenda, TanpaDenda
from models.anggota import Anggota
from models.buku import Buku
from models.peminjaman import Peminjaman


class TestAturan(unittest.TestCase):
    def setUp(self):
        self.a = Anggota("A1", "Nama", ""); self.b = Buku("1", "Judul", "Penulis")

    # ---- tes M2 (regresi) ----
    def test_anggota_terdaftar(self):
        self.assertTrue(AturanAnggotaTerdaftar().periksa(self.a, self.b, 0).lolos)

    def test_anggota_tidak_terdaftar(self):
        self.assertFalse(AturanAnggotaTerdaftar().periksa(None, self.b, 0).lolos)

    def test_buku_ditemukan(self):
        self.assertFalse(AturanBukuDitemukan().periksa(self.a, None, 0).lolos)

    def test_buku_tidak_tersedia(self):
        self.b.tandai_dipinjam()
        hasil = AturanBukuTersedia().periksa(self.a, self.b, 0)
        self.assertFalse(hasil.lolos)
        self.assertIn("habis", hasil.pesan)

    # ---- tes baru M3 ----
    def test_batas_pinjam_tepat_di_batas(self):
        self.assertTrue(AturanBatasPinjam(3).periksa(self.a, self.b, 2).lolos)
        self.assertFalse(AturanBatasPinjam(3).periksa(self.a, self.b, 3).lolos)


class TestKebijakanDenda(unittest.TestCase):
    def setUp(self):
        self.t = Peminjaman("T1", Buku("1", "J", "P"), Anggota("A1", "N"), date(2026, 12, 1), 7)

    def test_denda_per_hari(self):
        self.assertEqual(DendaPerHari(1000).hitung(self.t, date(2026, 12, 8)), 0)
        self.assertEqual(DendaPerHari(1000).hitung(self.t, date(2026, 12, 11)), 3000)

    def test_kebijakan_denda_bisa_diganti(self):
        # LSP: semua turunan KebijakanDenda dapat dipakai di tempat yang sama
        for kebijakan in (DendaPerHari(500), TanpaDenda()):
            self.assertIsInstance(kebijakan, KebijakanDenda)
            self.assertGreaterEqual(kebijakan.hitung(self.t, date(2026, 12, 20)), 0)
        self.assertEqual(TanpaDenda().hitung(self.t, date(2026, 12, 20)), 0)
