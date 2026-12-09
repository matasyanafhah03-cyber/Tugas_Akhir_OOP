TERSEDIA = "tersedia"
DIPINJAM = "dipinjam"   # semua eksemplar sedang dipinjam


def _cek_jumlah(jumlah, nama="Jumlah"):
    if isinstance(jumlah, bool) or not isinstance(jumlah, int):
        raise ValueError(f"{nama} harus berupa angka bulat")
    if jumlah < 1:
        raise ValueError(f"{nama} minimal 1")
    return jumlah


class Buku:
    def __init__(self, isbn: str, judul: str, penulis: str, jumlah: int = 1):
        if not isbn or not isbn.strip():
            raise ValueError("ISBN tidak boleh kosong")
        if not judul or not judul.strip():
            raise ValueError("Judul buku tidak boleh kosong")
        if not penulis or not penulis.strip():
            raise ValueError("Penulis tidak boleh kosong")
        self._isbn = isbn.strip()
        self._judul = judul.strip()
        self._penulis = penulis.strip()
        self._jumlah_total = _cek_jumlah(jumlah, "Jumlah buku")
        self._jumlah_tersedia = self._jumlah_total

    @classmethod
    def pulihkan(cls, isbn, judul, penulis, jumlah_total, jumlah_tersedia):
        buku = cls(isbn, judul, penulis, jumlah_total)
        if not 0 <= jumlah_tersedia <= jumlah_total:
            raise ValueError("Stok tersedia tidak valid")
        buku._jumlah_tersedia = jumlah_tersedia
        return buku

    @property
    def isbn(self): return self._isbn
    @property
    def judul(self): return self._judul
    @property
    def penulis(self): return self._penulis
    @property
    def jumlah_total(self): return self._jumlah_total
    @property
    def jumlah_tersedia(self): return self._jumlah_tersedia

    @property
    def status(self):
        return TERSEDIA if self._jumlah_tersedia > 0 else DIPINJAM

    def tersedia(self) -> bool:
        return self._jumlah_tersedia > 0

    def tambah_stok(self, jumlah: int) -> None:
        jumlah = _cek_jumlah(jumlah, "Jumlah tambahan stok")
        self._jumlah_total += jumlah
        self._jumlah_tersedia += jumlah

    def tandai_dipinjam(self) -> None:
        if not self.tersedia():
            raise ValueError(f"Stok buku '{self._judul}' habis, semua sedang dipinjam")
        self._jumlah_tersedia -= 1

    def tandai_tersedia(self) -> None:
        if self._jumlah_tersedia >= self._jumlah_total:
            raise ValueError(f"Semua eksemplar '{self._judul}' sudah ada di perpustakaan")
        self._jumlah_tersedia += 1
