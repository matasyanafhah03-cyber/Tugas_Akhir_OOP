import os
import sqlite3
import tempfile
import unittest
from datetime import date

from buku import Buku, DIPINJAM
from denda import DendaPerHari, format_rupiah
from main import buat_layanan
from aturan_peminjaman import aturan_bawaan
from layanan_perpustakaan import LayananPerpustakaan
from memori import MemoriRepositoriBuku, MemoriRepositoriAnggota, MemoriRepositoriTransaksi


class TestStokBuku(unittest.TestCase):
    def test_buku_punya_jumlah_eksemplar(self):
        b = Buku("1", "Judul", "Penulis", 3)
        self.assertEqual((b.jumlah_total, b.jumlah_tersedia), (3, 3))

    def test_jumlah_tidak_valid_ditolak(self):
        for salah in (0, -1, "2", 1.5):
            with self.assertRaises(ValueError):
                Buku("1", "Judul", "Penulis", salah)

    def test_pinjam_mengurangi_stok_sampai_habis(self):
        b = Buku("1", "Judul", "Penulis", 2)
        b.tandai_dipinjam()
        self.assertTrue(b.tersedia())
        b.tandai_dipinjam()
        self.assertFalse(b.tersedia())
        self.assertEqual(b.status, DIPINJAM)
        with self.assertRaises(ValueError):
            b.tandai_dipinjam()

    def test_kembali_tidak_boleh_melebihi_total(self):
        b = Buku("1", "Judul", "Penulis", 1)
        with self.assertRaises(ValueError):
            b.tandai_tersedia()

    def test_tambah_stok(self):
        b = Buku("1", "Judul", "Penulis", 1)
        b.tandai_dipinjam()
        b.tambah_stok(2)
        self.assertEqual((b.jumlah_total, b.jumlah_tersedia), (3, 2))


class TestLayananStokDenda(unittest.TestCase):
    def setUp(self):
        self.tanggal = date(2026, 12, 1)
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.path = os.path.join(self._tmp.name, "uji.db")
        self.l = self.buka()
        self.l.tambah_buku("978-1", "Python", "Andi", 2)
        self.l.tambah_anggota("A001", "Mata", "")
        self.l.tambah_anggota("A002", "Revian", "")

    def buka(self):
        layanan = buat_layanan(self.path)
        layanan._hari_ini = lambda: self.tanggal
        return layanan

    def test_dua_anggota_bisa_pinjam_judul_sama(self):
        self.assertTrue(self.l.catat_peminjaman("A001", "978-1").berhasil)
        self.assertTrue(self.l.catat_peminjaman("A002", "978-1").berhasil)
        self.assertFalse(self.l.catat_peminjaman("A001", "978-1").berhasil)  # stok habis

    def test_stok_tersimpan_di_database(self):
        self.l.catat_peminjaman("A001", "978-1")
        self.l.tambah_stok("978-1", 3)
        buku = self.buka().daftar_buku()[0]
        self.assertEqual((buku.jumlah_total, buku.jumlah_tersedia), (5, 4))

    def test_tambah_stok_buku_tidak_ada(self):
        self.assertFalse(self.l.tambah_stok("999", 1).berhasil)

    def test_cek_ketersediaan_menampilkan_jumlah(self):
        self.l.catat_peminjaman("A001", "978-1")
        self.assertIn("1 dari 2", self.l.cek_ketersediaan("978-1").pesan)

    def test_jatuh_tempo_tujuh_hari(self):
        t = self.l.catat_peminjaman("A001", "978-1").data
        self.assertEqual(t.jatuh_tempo, date(2026, 12, 8))

    def test_kembali_tepat_waktu_tanpa_denda(self):
        t = self.l.catat_peminjaman("A001", "978-1").data
        self.tanggal = date(2026, 12, 8)
        h = self.l.kembalikan_buku(t.id_transaksi, date(2026, 12, 8))
        self.assertTrue(h.berhasil)
        self.assertEqual(h.data.denda, 0)

    def test_terlambat_kena_denda_dan_tersimpan(self):
        t = self.l.catat_peminjaman("A001", "978-1").data
        self.tanggal = date(2026, 12, 11)
        h = self.l.kembalikan_buku(t.id_transaksi, date(2026, 12, 11))  # telat 3 hari
        self.assertEqual(h.data.denda, 3000)
        self.assertIn("Rp3.000", h.pesan)
        t2 = self.buka().riwayat_transaksi()[0]
        self.assertEqual((t2.denda, t2.jatuh_tempo), (3000, date(2026, 12, 8)))

    def test_tanggal_kembali_sebelum_pinjam_ditolak(self):
        t = self.l.catat_peminjaman("A001", "978-1").data
        self.assertFalse(self.l.kembalikan_buku(t.id_transaksi, date(2026, 11, 30)).berhasil)
        self.assertEqual(self.buka().daftar_buku()[0].jumlah_tersedia, 1)

    def test_daftar_denda_termasuk_yang_belum_kembali(self):
        t1 = self.l.catat_peminjaman("A001", "978-1").data
        self.l.catat_peminjaman("A002", "978-1")
        self.tanggal = date(2026, 12, 10)
        self.l.kembalikan_buku(t1.id_transaksi, date(2026, 12, 10))  # telat 2 hari
        self.tanggal = date(2026, 12, 13)                             # A002 telat 5 hari
        daftar = self.l.daftar_denda()
        self.assertEqual([d.denda for d in daftar], [2000, 5000])
        self.assertEqual(len(self.l.daftar_denda("a002")), 1)

    def test_kebijakan_denda_bisa_diganti(self):
        layanan = LayananPerpustakaan(
            MemoriRepositoriBuku(), MemoriRepositoriAnggota(), MemoriRepositoriTransaksi(),
            aturan_bawaan(), hari_ini=lambda: date(2026, 12, 6),
            kebijakan_denda=DendaPerHari(lama_pinjam_hari=3, tarif_per_hari=500))
        layanan.tambah_buku("1", "Judul", "Penulis")
        layanan.tambah_anggota("A1", "Nama", "")
        t = layanan.catat_peminjaman("A1", "1").data      # dipinjam 2026-12-06
        self.assertEqual(t.jatuh_tempo, date(2026, 12, 9))
        layanan._hari_ini = lambda: date(2026, 12, 11)
        self.assertEqual(layanan.kembalikan_buku("T001", date(2026, 12, 11)).data.denda, 1000)

    def test_format_rupiah(self):
        self.assertEqual(format_rupiah(12500), "Rp12.500")


class TestMigrasiDatabaseLama(unittest.TestCase):
    def test_database_tanpa_kolom_stok_dan_denda(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = os.path.join(tmp.name, "lama.db")
        conn = sqlite3.connect(path)
        conn.execute("CREATE TABLE buku (isbn TEXT PRIMARY KEY, judul TEXT NOT NULL, "
                     "penulis TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'tersedia')")
        conn.execute("CREATE TABLE anggota (id_anggota TEXT PRIMARY KEY, nama TEXT NOT NULL, "
                     "kontak TEXT NOT NULL DEFAULT '')")
        conn.execute("CREATE TABLE peminjaman (id_transaksi TEXT PRIMARY KEY, id_anggota TEXT NOT NULL, "
                     "isbn TEXT NOT NULL, tanggal_pinjam TEXT, tanggal_kembali TEXT, status TEXT)")
        conn.execute("INSERT INTO buku VALUES ('978-1', 'Python', 'Andi', 'dipinjam')")
        conn.execute("INSERT INTO buku VALUES ('978-2', 'OOP', 'Budi', 'tersedia')")
        conn.execute("INSERT INTO anggota VALUES ('A001', 'Mata', '')")
        conn.execute("INSERT INTO peminjaman VALUES ('T001', 'A001', '978-1', '2026-12-01', NULL, 'aktif')")
        conn.commit()
        conn.close()

        l = buat_layanan(path)
        stok = {b.isbn: (b.jumlah_total, b.jumlah_tersedia) for b in l.daftar_buku()}
        self.assertEqual(stok, {"978-1": (1, 0), "978-2": (1, 1)})
        t = l.riwayat_transaksi()[0]
        self.assertEqual((t.jatuh_tempo, t.denda), (date(2026, 12, 8), 0))
        self.assertTrue(l.kembalikan_buku("T001", date(2026, 12, 8)).berhasil)


if __name__ == "__main__":
    unittest.main()
