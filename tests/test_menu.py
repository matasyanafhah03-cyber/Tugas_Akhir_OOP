import io
import unittest
from contextlib import redirect_stdout

from main import buat_layanan_memori
from services.kontrak_layanan import LayananKatalog
from tampilan.menu_cli import MenuCLI
from tampilan.penampil import KonsolPenampil


def masukan(*baris):
    """Membuat fungsi baca() palsu; EOFError jika masukan habis."""
    antrean = list(baris)
    def baca(_label=""):
        if not antrean:
            raise EOFError
        return antrean.pop(0)
    return baca


def jalankan(menu):
    keluaran = io.StringIO()
    with redirect_stdout(keluaran):
        menu.jalankan()
    return keluaran.getvalue()


class TestMenuCLI(unittest.TestCase):
    def setUp(self):
        self.l = buat_layanan_memori()

    def menu(self, *baris):
        return MenuCLI(self.l, self.l, self.l, KonsolPenampil(), masukan(*baris))

    def test_batal_saat_tambah_buku(self):
        out = jalankan(self.menu("1", "978-1", "batal", "0"))
        self.assertIn("[BATAL] Input dibatalkan", out)
        self.assertEqual(self.l.daftar_buku(), [])          # tidak ada data setengah jadi

    def test_batal_saat_pinjam_lalu_lanjut_menu(self):
        self.l.tambah_buku("978-1", "Python", "Andi")
        out = jalankan(self.menu("7", "BATAL", "2", "0"))
        self.assertIn("[BATAL]", out)
        self.assertIn("Katalog buku (1 data)", out)          # menu tetap berjalan
        self.assertEqual(self.l.transaksi_aktif(), [])

    def test_eof_tidak_traceback(self):
        out = jalankan(self.menu())
        self.assertIn("Program dihentikan.", out)

    def test_menu_tidak_valid_dan_judul_rapi(self):
        out = jalankan(self.menu("99", "0"))
        self.assertIn("[GAGAL] Menu '99' tidak tersedia", out)
        self.assertNotIn("\\n=====", out)                     # bug M2: "\n" tercetak literal

    def test_isp_menu_katalog_cukup_dengan_kontrak_katalog(self):
        class KatalogPalsu(LayananKatalog):
            def tambah_buku(self, *a): ...
            def tambah_stok(self, *a): ...
            def daftar_buku(self): return []
            def cari_buku(self, k): return []
            def cek_ketersediaan(self, isbn): ...
        menu = MenuCLI(KatalogPalsu(), None, None, KonsolPenampil(), masukan("2", "0"))
        self.assertIn("Katalog buku (0 data)", jalankan(menu))
