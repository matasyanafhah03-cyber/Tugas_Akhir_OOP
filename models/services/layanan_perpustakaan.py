from datetime import date

from aturan.aturan_peminjaman import HasilPeriksa
from aturan.kebijakan_denda import DendaPerHari
from models.anggota import Anggota
from models.buku import Buku
from models.peminjaman import Peminjaman
from services.kontrak_layanan import LayananKatalog, LayananKeanggotaan, LayananTransaksi


class HasilProses:
    def __init__(self, berhasil, pesan, data=None):
        self.berhasil, self.pesan, self.data = berhasil, pesan, data


def _ke_angka(nilai, nama):
    """Mengubah input (teks/angka) menjadi int >= 1, atau ValueError."""
    try:
        angka = int(str(nilai).strip())
    except (TypeError, ValueError):
        raise ValueError(f"{nama} harus berupa angka bulat") from None
    if angka < 1:
        raise ValueError(f"{nama} minimal 1")
    return angka


def format_rupiah(nilai):
    return "Rp" + f"{nilai:,}".replace(",", ".")


class LayananPerpustakaan(LayananKatalog, LayananKeanggotaan, LayananTransaksi):
    def __init__(self, repo_buku, repo_anggota, repo_transaksi, daftar_aturan,
                 kebijakan_denda=None, lama_pinjam=7, hari_ini=date.today):
        self._repo_buku = repo_buku
        self._repo_anggota = repo_anggota
        self._repo_transaksi = repo_transaksi
        self._daftar_aturan = list(daftar_aturan)
        self._kebijakan_denda = kebijakan_denda or DendaPerHari(1000)
        self._lama_pinjam = lama_pinjam
        self._hari_ini = hari_ini

    # ---------- katalog ----------
    def tambah_buku(self, isbn, judul, penulis, stok="1"):
        try:
            buku = Buku(isbn, judul, penulis, _ke_angka(stok, "Jumlah eksemplar"))
            if self._repo_buku.cari_isbn(buku.isbn):
                return HasilProses(False, f"ISBN {buku.isbn} sudah terdaftar; gunakan menu Tambah stok")
            self._repo_buku.simpan(buku)
            return HasilProses(True, f"Buku '{buku.judul}' ({buku.stok} eksemplar) berhasil ditambahkan", buku)
        except ValueError as e:
            return HasilProses(False, str(e))

    def tambah_stok(self, isbn, jumlah):
        buku = self._repo_buku.cari_isbn(isbn or "")
        if buku is None:
            return HasilProses(False, "Buku tidak ditemukan")
        try:
            buku.tambah_stok(_ke_angka(jumlah, "Jumlah tambahan"))
        except ValueError as e:
            return HasilProses(False, str(e))
        self._repo_buku.simpan(buku)
        return HasilProses(True, f"Stok '{buku.judul}' sekarang {buku.stok_tersedia}/{buku.stok}", buku)

    def cari_buku(self, kata_kunci):
        k = (kata_kunci or "").strip().lower()
        return [b for b in self._repo_buku.semua()
                if k in b.isbn.lower() or k in b.judul.lower() or k in b.penulis.lower()]

    def daftar_buku(self): return self._repo_buku.semua()

    def cek_ketersediaan(self, isbn):
        buku = self._repo_buku.cari_isbn(isbn or "")
        if buku is None:
            return HasilProses(False, "Buku tidak ditemukan")
        return HasilProses(True, f"{buku.judul}: {buku.status} "
                                 f"({buku.stok_tersedia} dari {buku.stok} eksemplar ada di rak)", buku)

    # ---------- keanggotaan ----------
    def tambah_anggota(self, id_anggota, nama, kontak=""):
        try:
            anggota = Anggota(id_anggota, nama, kontak)
            if self._repo_anggota.cari_id(anggota.id_anggota):
                return HasilProses(False, f"ID anggota {anggota.id_anggota} sudah terdaftar")
            self._repo_anggota.simpan(anggota)
            return HasilProses(True, f"Anggota '{anggota.nama}' berhasil ditambahkan", anggota)
        except ValueError as e:
            return HasilProses(False, str(e))

    def daftar_anggota(self): return self._repo_anggota.semua()

    # ---------- transaksi ----------
    def _jumlah_pinjaman_aktif(self, anggota):
        if anggota is None:
            return 0
        return sum(1 for t in self._repo_transaksi.semua()
                   if t.anggota.id_anggota == anggota.id_anggota and t.status == Peminjaman.AKTIF)

    def _id_berikutnya(self):
        nomor = [int(t.id_transaksi[1:]) for t in self._repo_transaksi.semua()
                 if t.id_transaksi[1:].isdigit()]
        return f"T{(max(nomor) + 1) if nomor else 1:03d}"

    def catat_peminjaman(self, id_anggota, isbn):
        anggota = self._repo_anggota.cari_id(id_anggota or "")
        buku = self._repo_buku.cari_isbn(isbn or "")
        aktif = self._jumlah_pinjaman_aktif(anggota)
        for aturan in self._daftar_aturan:                      # polimorfik (OCP)
            hasil = aturan.periksa(anggota, buku, aktif)
            if not isinstance(hasil, HasilPeriksa):              # penjaga kontrak (LSP)
                raise TypeError("Aturan peminjaman harus mengembalikan HasilPeriksa")
            if not hasil.lolos:
                return HasilProses(False, f"Peminjaman ditolak: {hasil.pesan}")
        transaksi = Peminjaman(self._id_berikutnya(), buku, anggota,
                               self._hari_ini(), self._lama_pinjam)
        transaksi.proses_peminjaman()                            # stok berkurang 1
        self._repo_buku.simpan(buku)                             # M3: stok ikut tersimpan
        self._repo_transaksi.simpan(transaksi)
        return HasilProses(True, f"Peminjaman berhasil dicatat ({transaksi.id_transaksi}); "
                                 f"jatuh tempo {transaksi.jatuh_tempo}", transaksi)

    def kembalikan_buku(self, id_transaksi):
        transaksi = self._repo_transaksi.cari_id(id_transaksi or "")
        if transaksi is None:
            return HasilProses(False, "ID transaksi tidak ditemukan")
        if transaksi.status != Peminjaman.AKTIF:
            return HasilProses(False, "Transaksi sudah selesai")
        hari_ini = self._hari_ini()
        terlambat = transaksi.hari_terlambat(hari_ini)
        denda = self._kebijakan_denda.hitung(transaksi, hari_ini)   # polimorfik (OCP)
        transaksi.proses_pengembalian(hari_ini, denda)              # stok bertambah 1
        self._repo_buku.simpan(transaksi.buku)                      # M3: stok ikut tersimpan
        self._repo_transaksi.simpan(transaksi)                      # M3: status selesai tersimpan
        if terlambat:
            info = f"terlambat {terlambat} hari, denda {format_rupiah(denda)}"
        else:
            info = "tepat waktu, tanpa denda"
        return HasilProses(True, f"Pengembalian '{transaksi.buku.judul}' berhasil ({info})", transaksi)

    def riwayat_transaksi(self):
        return self._repo_transaksi.semua()

    def riwayat_anggota(self, id_anggota):
        anggota = self._repo_anggota.cari_id(id_anggota or "")
        if anggota is None:
            return []
        return [t for t in self._repo_transaksi.semua()
                if t.anggota.id_anggota == anggota.id_anggota]

    def transaksi_aktif(self):
        return [t for t in self._repo_transaksi.semua() if t.status == Peminjaman.AKTIF]
