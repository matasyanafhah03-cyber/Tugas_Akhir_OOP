"""Tampilan web (M3) memakai http.server bawaan Python, tanpa library tambahan.

Seperti MenuCLI, class ini hanya bergantung pada tiga kontrak layanan
(LayananKatalog, LayananKeanggotaan, LayananTransaksi), sehingga logika
peminjaman tidak ditulis ulang untuk tampilan web (DIP + ISP).
"""
import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

FOLDER_WEB = os.path.join(os.path.dirname(__file__), "web")


def _tanggal(t):
    return t.isoformat() if t else None


def buku_ke_dict(b):
    return {"isbn": b.isbn, "judul": b.judul, "penulis": b.penulis, "stok": b.stok,
            "stok_tersedia": b.stok_tersedia, "status": b.status}


def anggota_ke_dict(a):
    return {"id_anggota": a.id_anggota, "nama": a.nama, "kontak": a.kontak}


def transaksi_ke_dict(t, hari_ini=None):
    data = {"id_transaksi": t.id_transaksi, "id_anggota": t.anggota.id_anggota,
            "nama_anggota": t.anggota.nama, "isbn": t.buku.isbn, "judul": t.buku.judul,
            "tanggal_pinjam": _tanggal(t.tanggal_pinjam), "jatuh_tempo": _tanggal(t.jatuh_tempo),
            "tanggal_kembali": _tanggal(t.tanggal_kembali), "denda": t.denda, "status": t.status}
    if hari_ini is not None and t.status == "aktif":
        data["hari_terlambat"] = t.hari_terlambat(hari_ini)
    return data


def hasil_ke_dict(hasil):
    return {"berhasil": hasil.berhasil, "pesan": hasil.pesan}


class WebPerpustakaan:
    """Menerjemahkan permintaan HTTP menjadi pemanggilan kontrak layanan."""

    def __init__(self, katalog, keanggotaan, transaksi, hari_ini):
        self._katalog = katalog
        self._keanggotaan = keanggotaan
        self._transaksi = transaksi
        self._hari_ini = hari_ini

    # ---- GET ----
    def ambil(self, jalur, query):
        hari_ini = self._hari_ini()
        if jalur == "/api/info":
            return {"hari_ini": hari_ini.isoformat()}
        if jalur == "/api/buku":
            kunci = query.get("cari", [""])[0]
            daftar = self._katalog.cari_buku(kunci) if kunci else self._katalog.daftar_buku()
            return [buku_ke_dict(b) for b in daftar]
        if jalur == "/api/anggota":
            return [anggota_ke_dict(a) for a in self._keanggotaan.daftar_anggota()]
        if jalur == "/api/transaksi/aktif":
            return [transaksi_ke_dict(t, hari_ini) for t in self._transaksi.transaksi_aktif()]
        if jalur == "/api/transaksi":
            id_anggota = query.get("anggota", [""])[0]
            daftar = (self._transaksi.riwayat_anggota(id_anggota) if id_anggota
                      else self._transaksi.riwayat_transaksi())
            return [transaksi_ke_dict(t) for t in daftar]
        return None

    # ---- POST ----
    def kirim(self, jalur, data):
        d = lambda k: str(data.get(k, ""))
        if jalur == "/api/buku":
            return self._katalog.tambah_buku(d("isbn"), d("judul"), d("penulis"), d("stok") or "1")
        if jalur == "/api/buku/stok":
            return self._katalog.tambah_stok(d("isbn"), d("jumlah"))
        if jalur == "/api/anggota":
            return self._keanggotaan.tambah_anggota(d("id_anggota"), d("nama"), d("kontak"))
        if jalur == "/api/pinjam":
            return self._transaksi.catat_peminjaman(d("id_anggota"), d("isbn"))
        if jalur == "/api/kembali":
            return self._transaksi.kembalikan_buku(d("id_transaksi"))
        return None

    def buat_handler(self):
        web = self

        class Handler(BaseHTTPRequestHandler):
            def _json(self, kode, isi):
                badan = json.dumps(isi, ensure_ascii=False).encode("utf-8")
                self.send_response(kode)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(badan)))
                self.end_headers()
                self.wfile.write(badan)

            def do_GET(self):
                url = urlparse(self.path)
                if url.path in ("/", "/index.html"):
                    with open(os.path.join(FOLDER_WEB, "index.html"), "rb") as f:
                        badan = f.read()
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.send_header("Content-Length", str(len(badan)))
                    self.end_headers()
                    self.wfile.write(badan)
                    return
                isi = web.ambil(url.path, parse_qs(url.query))
                if isi is None:
                    self._json(404, {"berhasil": False, "pesan": "Halaman tidak ditemukan"})
                else:
                    self._json(200, isi)

            def do_POST(self):
                try:
                    panjang = int(self.headers.get("Content-Length", 0))
                    data = json.loads(self.rfile.read(panjang) or b"{}")
                    if not isinstance(data, dict):
                        raise ValueError
                except ValueError:
                    self._json(400, {"berhasil": False, "pesan": "Data yang dikirim tidak valid"})
                    return
                hasil = web.kirim(urlparse(self.path).path, data)
                if hasil is None:
                    self._json(404, {"berhasil": False, "pesan": "Halaman tidak ditemukan"})
                else:
                    self._json(200, hasil_ke_dict(hasil))

            def log_message(self, format, *args):
                pass  # terminal tetap bersih saat demo

        return Handler

    def jalankan(self, port=8000):
        server = HTTPServer(("127.0.0.1", port), self.buat_handler())
        print(f"Tampilan web berjalan di http://localhost:{port}")
        print("Buka alamat itu di browser. Tekan Ctrl+C di terminal untuk berhenti.")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nServer web dihentikan.")
        finally:
            server.server_close()
