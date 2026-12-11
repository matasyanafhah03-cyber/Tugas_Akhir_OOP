from abc import ABC, abstractmethod


class KebijakanDenda(ABC):
    """Kontrak cara menghitung denda keterlambatan (M3)."""

    @abstractmethod
    def hitung(self, transaksi, tanggal_kembali) -> int:
        raise NotImplementedError


class DendaPerHari(KebijakanDenda):
    """Denda = jumlah hari terlambat x tarif per hari."""

    def __init__(self, tarif_per_hari: int = 1000):
        if tarif_per_hari < 0:
            raise ValueError("Tarif denda tidak boleh negatif")
        self._tarif = tarif_per_hari

    @property
    def tarif(self): return self._tarif

    def hitung(self, transaksi, tanggal_kembali) -> int:
        return transaksi.hari_terlambat(tanggal_kembali) * self._tarif


class TanpaDenda(KebijakanDenda):
    def hitung(self, transaksi, tanggal_kembali) -> int:
        return 0
