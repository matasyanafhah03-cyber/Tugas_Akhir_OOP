import json
import threading
import unittest
from datetime import date
from http.server import HTTPServer
from urllib.request import Request, urlopen

from main import buat_layanan_memori, isi_data_contoh
from services.kontrak_layanan import LayananKatalog
from tampilan.web_server import WebPerpustakaan


class TestTampilanWeb(unittest.TestCase):
    """Tampilan web memakai layanan yang sama dengan CLI (DIP + ISP)."""

    def setUp(self):
        hari = lambda: date(2026, 12, 21)
        self.l = buat_layanan_memori(hari_ini=hari)
        isi_data_contoh(self.l)
        web = WebPerpustakaan(self.l, self.l, self.l, hari)
        self.server = HTTPServer(("127.0.0.1", 0), web.buat_handler())
        self.url = f"http://127.0.0.1:{self.server.server_port}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()

    def get(self, jalur):
        with urlopen(self.url + jalur) as r:
            return r.status, r.read().decode("utf-8")

    def post(self, jalur, data):
        req = Request(self.url + jalur, data=json.dumps(data).encode(),
                      headers={"Content-Type": "application/json"}, method="POST")
        with urlopen(req) as r:
            return json.loads(r.read())

    def test_halaman_utama_tampil(self):
        status, isi = self.get("/")
        self.assertEqual(status, 200)
        self.assertIn("Sistem Peminjaman Buku Perpustakaan", isi)

    def test_katalog_lewat_api(self):
        _, isi = self.get("/api/buku")
        self.assertEqual(len(json.loads(isi)), 3)
        _, isi = self.get("/api/buku?cari=struktur")
        self.assertEqual([b["judul"] for b in json.loads(isi)], ["Struktur Data dengan Python"])

    def test_pinjam_tolak_kembali_lewat_api(self):
        self.assertTrue(self.post("/api/pinjam", {"id_anggota": "A001", "isbn": "978-602-0001-02-8"})["berhasil"])
        gagal = self.post("/api/pinjam", {"id_anggota": "A002", "isbn": "978-602-0001-02-8"})
        self.assertFalse(gagal["berhasil"])
        self.assertIn("habis", gagal["pesan"])
        self.assertTrue(self.post("/api/kembali", {"id_transaksi": "T001"})["berhasil"])
        # perubahan dari web terlihat juga lewat layanan yang dipakai CLI
        self.assertEqual(self.l.riwayat_transaksi()[0].status, "selesai")

    def test_isp_web_katalog_cukup_dengan_kontrak_katalog(self):
        class KatalogPalsu(LayananKatalog):
            def tambah_buku(self, *a): ...
            def tambah_stok(self, *a): ...
            def daftar_buku(self): return []
            def cari_buku(self, k): return []
            def cek_ketersediaan(self, isbn): ...
        web = WebPerpustakaan(KatalogPalsu(), None, None, lambda: date(2026, 12, 21))
        self.assertEqual(web.ambil("/api/buku", {}), [])
