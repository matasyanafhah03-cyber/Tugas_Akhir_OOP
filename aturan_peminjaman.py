from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class HasilPeriksa:
    lolos: bool
    pesan: str = ""

    @classmethod
    def ok(cls):
        return cls(True, "")

    @classmethod
    def gagal(cls, alasan):
        return cls(False, alasan)


class AturanPeminjaman(ABC):
    @abstractmethod
    def periksa(self, anggota, buku, jumlah_pinjaman_aktif) -> HasilPeriksa:
        raise NotImplementedError


class AturanAnggotaTerdaftar(AturanPeminjaman):
    def periksa(self, anggota, buku, jumlah_pinjaman_aktif):
        if anggota is not None:
            return HasilPeriksa.ok()

        return HasilPeriksa.gagal("ID anggota tidak terdaftar")


class AturanBukuDitemukan(AturanPeminjaman):
    def periksa(self, anggota, buku, jumlah_pinjaman_aktif):
        if buku is not None:
            return HasilPeriksa.ok()

        return HasilPeriksa.gagal("Buku tidak ditemukan")


class AturanBukuTersedia(AturanPeminjaman):
    def periksa(self, anggota, buku, jumlah_pinjaman_aktif):
        if buku is not None and not buku.tersedia():
            return HasilPeriksa.gagal(
                f"Stok buku '{buku.judul}' habis, semua eksemplar sedang dipinjam"
            )

        return HasilPeriksa.ok()


class AturanBatasPinjam(AturanPeminjaman):
    def __init__(self, maksimal=3):
        self._maksimal = maksimal

    def periksa(self, anggota, buku, jumlah_pinjaman_aktif):
        if anggota is not None and jumlah_pinjaman_aktif >= self._maksimal:
            return HasilPeriksa.gagal(
                f"Anggota telah mencapai batas {self._maksimal} pinjaman"
            )

        return HasilPeriksa.ok()


def aturan_bawaan():
    return [
        AturanAnggotaTerdaftar(),
        AturanBukuDitemukan(),
        AturanBukuTersedia(),
        AturanBatasPinjam(3)
    ]
