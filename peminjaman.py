from datetime import date, timedelta


class Peminjaman:
    AKTIF = "aktif"
    SELESAI = "selesai"
    LAMA_PINJAM_BAWAAN = 7

    def __init__(self, id_transaksi: str, buku, anggota, tanggal_pinjam=None,
                 jatuh_tempo=None):
        self._id_transaksi = id_transaksi.strip().upper()
        self._buku = buku
        self._anggota = anggota
        self._tanggal_pinjam = tanggal_pinjam or date.today()
        self._jatuh_tempo = jatuh_tempo or (
            self._tanggal_pinjam + timedelta(days=self.LAMA_PINJAM_BAWAAN))
        self._tanggal_kembali = None
        self._denda = 0
        self._status = self.AKTIF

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

    def hari_terlambat(self, pada_tanggal=None):
        acuan = self._tanggal_kembali or pada_tanggal or date.today()
        return max(0, (acuan - self._jatuh_tempo).days)

    def proses_peminjaman(self):
        self._buku.tandai_dipinjam()

    def proses_pengembalian(self, tanggal_kembali=None, denda=0):
        if self._status != self.AKTIF:
            raise ValueError("Transaksi sudah selesai")
        tanggal_kembali = tanggal_kembali or date.today()
        if tanggal_kembali < self._tanggal_pinjam:
            raise ValueError("Tanggal kembali tidak boleh sebelum tanggal pinjam")
        self._buku.tandai_tersedia()
        self._tanggal_kembali = tanggal_kembali
        self._denda = denda
        self._status = self.SELESAI

    @classmethod
    def pulihkan(cls, id_transaksi, buku, anggota, tanggal_pinjam,
                 tanggal_kembali, status, jatuh_tempo=None, denda=0):
        if status not in (cls.AKTIF, cls.SELESAI):
            raise ValueError(f"Status transaksi tidak valid: {status}")
        t = cls(id_transaksi, buku, anggota, tanggal_pinjam, jatuh_tempo)
        t._tanggal_kembali = tanggal_kembali
        t._status = status
        t._denda = denda or 0
        return t
