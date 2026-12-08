import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout

from main import buat_layanan
from menu_cli import MenuCLI
from penampil import KonsolPenampil


class MasukanPalsu:
    """Meniru ketikan pengguna. Nilai KeyboardInterrupt berarti menekan Ctrl+C."""
    def __init__(self, daftar):
        self._daftar = list(daftar)

    def __call__(self, prompt=""):
        if not self._daftar:
            raise EOFError
        nilai = self._daftar.pop(0)
        if nilai is KeyboardInterrupt:
            raise KeyboardInterrupt
        return nilai


class TestMenuBatal(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.l = buat_layanan(os.path.join(self._tmp.name, "uji.db"))

    def jalankan(self, ketikan):
        keluaran = io.StringIO()
        with redirect_stdout(keluaran):
            MenuCLI(self.l, KonsolPenampil(), MasukanPalsu(ketikan)).jalankan()
        return keluaran.getvalue()

    def test_batal_di_tengah_tambah_buku(self):
        out = self.jalankan(["1", "978-1", "batal", "0"])
        self.assertIn("[BATAL]", out)
        self.assertIn("Program selesai", out)
        self.assertEqual(self.l.daftar_buku(), [])

    def test_ketik_nol_untuk_kembali(self):
        out = self.jalankan(["7", "0", "0"])
        self.assertIn("[BATAL]", out)
        self.assertIn("Program selesai", out)

    def test_ctrl_c_di_sub_menu_kembali_ke_menu_bukan_keluar(self):
        out = self.jalankan(["5", KeyboardInterrupt, "6", "0"])
        self.assertIn("[BATAL]", out)
        self.assertIn("Daftar anggota", out)   # masih bisa memilih menu lain

    def test_jumlah_bukan_angka_diminta_ulang(self):
        out = self.jalankan(["1", "978-1", "Python", "Andi", "dua", "2", "0"])
        self.assertIn("Masukkan angka", out)
        self.assertEqual(self.l.daftar_buku()[0].jumlah_total, 2)

    def test_tanggal_salah_diminta_ulang_lalu_batal(self):
        self.l.tambah_buku("978-1", "Python", "Andi")
        self.l.tambah_anggota("A001", "Mata", "")
        self.l.catat_peminjaman("A001", "978-1")
        out = self.jalankan(["8", "T001", "besok", "batal", "0"])
        self.assertIn("Format tanggal", out)
        self.assertEqual(self.l.riwayat_transaksi()[0].status, "aktif")


if __name__ == "__main__":
    unittest.main()
