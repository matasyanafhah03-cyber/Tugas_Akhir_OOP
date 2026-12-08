from contextlib import nullcontext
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
                 daftar_aturan, hari_ini=date.today, kebijakan_denda=None,
                 unit_kerja=None):
        self._repo_buku = repo_buku
        self._repo_anggota = repo_anggota
        self._repo_transaksi = repo_transaksi
        self._daftar_aturan = list(daftar_aturan)
        self._hari_ini = hari_ini
        self._kebijakan_denda = kebijakan_denda or DendaPerHari()
        # Pembungkus transaksi atomik (mis. Database.transaksi). Bawaan: tanpa pembungkus,
        # sehingga repositori di memori tetap bisa dipakai.
        self._unit_kerja = unit_kerja or nullcontext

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
            return HasilProses(True, f"Buku '{buku.judul}' berhasil ditambahkan ({buku.jumlah_total} eksemplar)", buku)
        except (ValueError, AttributeError) as e:
            return HasilProses(False, str(e))

    def tambah_stok(self, isbn, jumlah):
        buku = self._repo_buku.cari_isbn(isbn or "")
        if buku is None:
            return HasilProses(False, "Buku tidak ditemukan")
        try:
            buku.tambah_stok(jumlah)
        except ValueError as e:
            return HasilProses(False, str(e))
        self._repo_buku.simpan(buku)
        return HasilProses(True, f"Stok '{buku.judul}' sekarang {buku.jumlah_total} eksemplar ({buku.jumlah_tersedia} tersedia)", buku)

    def cari_buku(self, kata_kunci):
        k = (kata_kunci or "").lower()
        return [b for b in self._repo_buku.semua()
                if k in b.isbn.lower() or k in b.judul.lower() or k in b.penulis.lower()]

    def daftar_buku(self): return self._repo_buku.semua()

    def cek_ketersediaan(self, isbn):
        buku = self._repo_buku.cari_isbn(isbn)
        if buku is None:
            return HasilProses(False, "Buku tidak ditemukan")
        return HasilProses(True, f"{buku.judul}: {buku.jumlah_tersedia} dari {buku.jumlah_total} eksemplar tersedia", buku)

    # ---------- Anggota ----------
    def tambah_anggota(self, id_anggota, nama, kontak=""):
        try:
            anggota = Anggota(id_anggota, nama, kontak)
            if self._repo_anggota.cari_id(anggota.id_anggota):
                return HasilProses(False, f"ID anggota {anggota.id_anggota} sudah terdaftar")
            self._repo_anggota.simpan(anggota)
            return HasilProses(True, f"Anggota '{anggota.nama}' berhasil ditambahkan", anggota)
        except (ValueError, AttributeError) as e:
            return HasilProses(False, str(e))

    def daftar_anggota(self): return self._repo_anggota.semua()

    # ---------- Transaksi ----------
    def _jumlah_pinjaman_aktif(self, anggota):
        if anggota is None:
            return 0
        return sum(1 for t in self._repo_transaksi.semua()
                   if t.anggota.id_anggota == anggota.id_anggota and t.status == Peminjaman.AKTIF)

    def _id_berikutnya(self):
        nomor = len(self._repo_transaksi.semua()) + 1
        while self._repo_transaksi.cari_id(f"T{nomor:03d}") is not None:
            nomor += 1
        return f"T{nomor:03d}"

    def catat_peminjaman(self, id_anggota, isbn):
        anggota = self._repo_anggota.cari_id(id_anggota or "")
        buku = self._repo_buku.cari_isbn(isbn or "")
        aktif = self._jumlah_pinjaman_aktif(anggota)
        for aturan in self._daftar_aturan:
            hasil = aturan.periksa(anggota, buku, aktif)
            if not isinstance(hasil, HasilPeriksa):
                raise TypeError("Aturan peminjaman harus mengembalikan HasilPeriksa")
            if not hasil.lolos:
                return HasilProses(False, f"Peminjaman ditolak: {hasil.pesan}")
        tanggal = self._hari_ini()
        transaksi = Peminjaman(self._id_berikutnya(), buku, anggota, tanggal,
                               self._kebijakan_denda.jatuh_tempo(tanggal))
        with self._unit_kerja():                  # stok dan transaksi disimpan bersamaan
            transaksi.proses_peminjaman()
            self._repo_buku.simpan(buku)          # stok tersedia berkurang 1
            self._repo_transaksi.simpan(transaksi)
        return HasilProses(True, f"Peminjaman berhasil dicatat ({transaksi.id_transaksi}), kembalikan paling lambat {transaksi.jatuh_tempo}", transaksi)

    def kembalikan_buku(self, id_transaksi, tanggal_kembali=None):
        transaksi = self._repo_transaksi.cari_id(id_transaksi or "")
        if transaksi is None:
            return HasilProses(False, "ID transaksi tidak ditemukan")
        if transaksi.status != Peminjaman.AKTIF:
            return HasilProses(False, "Transaksi sudah selesai")
        tanggal = tanggal_kembali or self._hari_ini()
        if tanggal > self._hari_ini():
            return HasilProses(False, "Tanggal kembali tidak boleh melewati hari ini")
        terlambat = max(0, (tanggal - transaksi.jatuh_tempo).days)
        denda = self._kebijakan_denda.hitung(terlambat)
        try:
            transaksi.proses_pengembalian(tanggal, denda)
        except ValueError as e:
            return HasilProses(False, str(e))
        with self._unit_kerja():                  # stok dan transaksi disimpan bersamaan
            self._repo_buku.simpan(transaksi.buku)    # stok tersedia bertambah 1
            self._repo_transaksi.simpan(transaksi)
        pesan = f"Pengembalian '{transaksi.buku.judul}' berhasil"
        if denda > 0:
            pesan += f"; terlambat {terlambat} hari, denda {format_rupiah(denda)}"
        else:
            pesan += "; tepat waktu, tidak ada denda"
        return HasilProses(True, pesan, transaksi)

    def riwayat_transaksi(self):
        return self._repo_transaksi.semua()

    def riwayat_anggota(self, id_anggota):
        anggota = self._repo_anggota.cari_id(id_anggota or "")
        if anggota is None:
            return []
        return [t for t in self._repo_transaksi.semua()
                if t.anggota.id_anggota == anggota.id_anggota]

    # ---------- Denda ----------
    def daftar_denda(self, id_anggota=None):
        hari_ini = self._hari_ini()
        hasil = []
        for t in self._repo_transaksi.semua():
            if id_anggota and t.anggota.id_anggota != id_anggota.strip().upper():
                continue
            if t.status == Peminjaman.SELESAI:
                denda = t.denda
            else:
                denda = self._kebijakan_denda.hitung(t.hari_terlambat(hari_ini))
            if denda > 0:
                hasil.append(InfoDenda(t, t.hari_terlambat(hari_ini), denda))
        return hasil
