TERSEDIA = "tersedia"
HABIS = "habis"


class Buku:
    """Satu judul buku beserta jumlah eksemplarnya (stok)."""

    def __init__(self, isbn: str, judul: str, penulis: str,
                 stok: int = 1, stok_tersedia: int | None = None):
        if not isbn or not isbn.strip():
            raise ValueError("ISBN tidak boleh kosong")
        if not judul or not judul.strip():
            raise ValueError("Judul buku tidak boleh kosong")
        if not penulis or not penulis.strip():
            raise ValueError("Penulis tidak boleh kosong")
        if not isinstance(stok, int) or stok < 1:
            raise ValueError("Jumlah eksemplar minimal 1")
        if stok_tersedia is None:
            stok_tersedia = stok
        if not isinstance(stok_tersedia, int) or not 0 <= stok_tersedia <= stok:
            raise ValueError("Stok tersedia harus di antara 0 dan jumlah eksemplar")
        self._isbn = isbn.strip()
        self._judul = judul.strip()
        self._penulis = penulis.strip()
        self._stok = stok
        self._stok_tersedia = stok_tersedia

    @property
    def isbn(self): return self._isbn
    @property
    def judul(self): return self._judul
    @property
    def penulis(self): return self._penulis
    @property
    def stok(self): return self._stok
    @property
    def stok_tersedia(self): return self._stok_tersedia

    @property
    def status(self):
        return TERSEDIA if self.tersedia() else HABIS

    def tersedia(self) -> bool:
        return self._stok_tersedia > 0

    def tandai_dipinjam(self) -> None:
        """Satu eksemplar keluar. Ditolak bila stok sudah habis."""
        if not self.tersedia():
            raise ValueError(f"Stok buku '{self._judul}' habis")
        self._stok_tersedia -= 1

    def tandai_tersedia(self) -> None:
        """Satu eksemplar kembali. Ditolak bila semua eksemplar sudah ada di rak."""
        if self._stok_tersedia >= self._stok:
            raise ValueError(f"Semua eksemplar '{self._judul}' sudah ada di perpustakaan")
        self._stok_tersedia += 1

    def tambah_stok(self, jumlah: int) -> None:
        if not isinstance(jumlah, int) or jumlah < 1:
            raise ValueError("Jumlah tambahan stok minimal 1")
        self._stok += jumlah
        self._stok_tersedia += jumlah
