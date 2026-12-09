from abc import ABC, abstractmethod
from datetime import timedelta


class KebijakanDenda(ABC):
    """Layanan hanya bergantung pada abstraksi ini (DIP),
    cara hitung denda bisa diganti tanpa ubah layanan (OCP)."""

    @abstractmethod
    def jatuh_tempo(self, tanggal_pinjam): ...

    @abstractmethod
    def hitung(self, hari_terlambat) -> int: ...


class DendaPerHari(KebijakanDenda):
    def __init__(self, lama_pinjam_hari=7, tarif_per_hari=1000):
        if lama_pinjam_hari < 1:
            raise ValueError("Lama pinjam minimal 1 hari")
        if tarif_per_hari < 0:
            raise ValueError("Tarif denda tidak boleh negatif")
        self._lama = lama_pinjam_hari
        self._tarif = tarif_per_hari

    @property
    def lama_pinjam_hari(self): return self._lama
    @property
    def tarif_per_hari(self): return self._tarif

    def jatuh_tempo(self, tanggal_pinjam):
        return tanggal_pinjam + timedelta(days=self._lama)

    def hitung(self, hari_terlambat):
        return max(0, hari_terlambat) * self._tarif


def format_rupiah(nilai):
    return "Rp" + f"{nilai:,}".replace(",", ".")
