from datetime import date

from buku import Buku
from anggota import Anggota
from peminjaman import Peminjaman
from aturan_peminjaman import HasilPeriksa
from denda import DendaPerHari, format_rupiah


class HasilProses:
    def __init__(self, berhasil, pesan, data=None):
        self.berhasil, self.pesan, self.data = berhasil, pesan, data


class InfoDenda:
    def __init__(self, transaksi, hari_terlambat, denda):
        self.transaksi = transaksi
        self.hari_terlambat = hari_terlambat
        self.denda = denda

    @property
    def keterangan(self):
        if self.transaksi.status == Peminjaman.AKTIF:
            return "belum dikembalikan (denda terus bertambah)"
        return "sudah dikembalikan"


class LayananPerpustakaan:
    def __init__(self, repo_buku, repo_anggota, repo_transaksi,
                 daftar_aturan, hari_ini=date.today, kebijakan_denda=None):
        self._repo_buku = repo_buku
        self._repo_anggota = repo_anggota
        self._repo_transaksi = repo_transaksi
        self._daftar_aturan = list(daftar_aturan)
        self._hari_ini = hari_ini
        self._kebijakan_denda = kebijakan_denda or DendaPerHari()

    @property
    def kebijakan_denda(self):
        return self._kebijakan_denda

    # ---------- Buku ----------
    def tambah_buku(self, isbn, judul, penulis, jumlah=1):
        try:
            buku = Buku(isbn, judul, penulis, jumlah)
            if self._repo_buku.cari_isbn(buku.isbn):
                return HasilProses(False, f"ISBN {buku.isbn} sudah terdaftar (gunakan menu tambah stok)")
            self._repo_buku.simpan(buku)
            return HasilProses(True, f"Buku '{buku.judul}' berhasil di
