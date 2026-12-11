from datetime import date, timedelta


class Peminjaman:
    AKTIF = "aktif"
    SELESAI = "selesai"

    def __init__(self, id_transaksi: str, buku, anggota,
                 tanggal_pinjam: date | None = None, lama_pinjam: int = 7):
        if lama_pinjam < 1:
            raise ValueError("Lama pinjam minimal 1 hari")
        self._id_transaksi = id_transaksi.strip().upper()
        self._buku = buku
        self._anggota = anggota
        self._tanggal_pinjam = tanggal_pinjam or date.today()
        self._jatuh_tempo = self._tanggal_pinjam + timedelta(days=lama_pinjam)
        self._tanggal_kembali = None
        self._denda = 0
        self._status = self.AKTIF

    @classmethod
    def pulihkan(cls, id_transaksi, buku, anggota, tanggal_pinjam, jatuh_tempo,
                 status, tanggal_kembali=None, denda=0):
        """Membangun ulang transaksi dari database TANPA mengubah stok buku lagi."""
        if status not in (cls.AKTIF, cls.SELESAI):
            raise ValueError(f"Status transaksi tidak dikenal: {status}")
        transaksi = cls(id_transaksi, buku, anggota, tanggal_pinjam)
        transaksi._jatuh_tempo = jatuh_tempo
        transaksi._status = status
        transaksi._tanggal_kembali = tanggal_kembali
        transaksi._denda = int(denda or 0)
        return transaksi

    @property
    def id_transaksi(self): return self._id_transaksi
    @property
    def buku(self): return self._buku
    @property
    def anggota(self): return self._anggota
    @property
    def tanggal_pinjam(self): return self._tanggal_pinjam
    @property
    def jatuh_tempo(self): return self._jatuh_tempo
    @property
    def tanggal_kembali(self): return self._tanggal_kembali
    @property
    def denda(self): return self._denda
    @property
    def status(self): return self._status

    def hari_terlambat(self, tanggal: date) -> int:
        return max(0, (tanggal - self._jatuh_tempo).days)

    def proses_peminjaman(self):
        self._buku.tandai_dipinjam()

    def proses_pengembalian(self, tanggal_kembali: date | None = None, denda: int = 0):
        if self._status != self.AKTIF:
            raise ValueError("Transaksi sudah selesai")
        if denda < 0:
            raise ValueError("Denda tidak boleh negatif")
        self._buku.tandai_tersedia()
        self._tanggal_kembali = tanggal_kembali or date.today()
        self._denda = denda
        self._status = self.SELESAI
