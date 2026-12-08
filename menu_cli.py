from datetime import date
from denda import format_rupiah


class BatalInput(Exception):
    """Dilempar saat pengguna membatalkan isian dan ingin kembali ke menu."""


KATA_BATAL = {"0", "batal", "b"}


class MenuCLI:
    PETUNJUK = "(ketik 0 / batal atau tekan Ctrl+C untuk kembali ke menu)"

    def __init__(self, layanan, penampil, masukan=input):
        self._layanan, self._penampil = layanan, penampil
        self._input = masukan
        self._petunjuk_tampil = False
        self._aksi = {
            "1": ("Tambah buku", self._tambah_buku),
            "2": ("Lihat katalog", self._lihat_katalog),
            "3": ("Cari buku", self._cari_buku),
            "4": ("Cek ketersediaan", self._cek_ketersediaan),
            "5": ("Tambah anggota", self._tambah_anggota),
            "6": ("Lihat anggota", self._lihat_anggota),
            "7": ("Pinjam buku", self._pinjam_buku),
            "8": ("Kembalikan buku", self._kembalikan_buku),
            "9": ("Riwayat transaksi", self._riwayat_transaksi),
            "10": ("Riwayat per anggota", self._riwayat_anggota),
            "11": ("Tambah stok buku", self._tambah_stok),
            "12": ("Cek denda", self._cek_denda),
        }

    # ----- input yang bisa dibatalkan -----
    def _tanya(self, label):
        if not self._petunjuk_tampil:
            print(self.PETUNJUK)
            self._petunjuk_tampil = True
        try:
            teks = self._input(f"{label}: ")
        except KeyboardInterrupt:
            raise BatalInput()
        if teks.strip().lower() in KATA_BATAL:
            raise BatalInput()
        return teks

    def _tanya_angka(self, label):
        while True:
            teks = self._tanya(label).strip()
            if teks.isdigit() and int(teks) >= 1:
                return int(teks)
            print("[GAGAL] Masukkan angka bulat minimal 1")

    def _tanya_tanggal(self, label):
        while True:
            teks = self._tanya(label).strip()
            if not teks:
                return None  # kosong = hari ini
            try:
                return date.fromisoformat(teks)
            except ValueError:
                print("[GAGAL] Format tanggal harus YYYY-MM-DD, contoh 2026-12-08")

    # ----- aksi tiap menu -----
    def _tambah_buku(self):
        isbn = self._tanya("ISBN")
        judul = self._tanya("Judul")
        penulis = self._tanya("Penulis")
        jumlah = self._tanya_angka("Jumlah eksemplar")
        self._penampil.tampilkan_hasil(self._layanan.tambah_buku(isbn, judul, penulis, jumlah))

    def _lihat_katalog(self):
        self._penampil.tampilkan_daftar("Katalog buku", self._layanan.daftar_buku())

    def _cari_buku(self):
        self._penampil.tampilkan_daftar("Hasil pencarian",
                                        self._layanan.cari_buku(self._tanya("Kata kunci")))

    def _cek_ketersediaan(self):
        self._penampil.tampilkan_hasil(self._layanan.cek_ketersediaan(self._tanya("ISBN")))

    def _tambah_anggota(self):
        id_anggota = self._tanya("ID anggota")
        nama = self._tanya("Nama")
        kontak = self._tanya("Kontak (boleh kosong)")
        self._penampil.tampilkan_hasil(self._layanan.tambah_anggota(id_anggota, nama, kontak))

    def _lihat_anggota(self):
        self._penampil.tampilkan_daftar("Daftar anggota", self._layanan.daftar_anggota())

    def _pinjam_buku(self):
        id_anggota = self._tanya("ID anggota")
        isbn = self._tanya("ISBN buku")
        self._penampil.tampilkan_hasil(self._layanan.catat_peminjaman(id_anggota, isbn))

    def _kembalikan_buku(self):
        id_transaksi = self._tanya("ID transaksi")
        tanggal = self._tanya_tanggal("Tanggal kembali YYYY-MM-DD (kosongkan = hari ini)")
        self._penampil.tampilkan_hasil(self._layanan.kembalikan_buku(id_transaksi, tanggal))

    def _riwayat_transaksi(self):
        self._penampil.tampilkan_daftar("Riwayat transaksi", self._layanan.riwayat_transaksi())

    def _riwayat_anggota(self):
        self._penampil.tampilkan_daftar("Riwayat anggota",
                                        self._layanan.riwayat_anggota(self._tanya("ID anggota")))

    def _tambah_stok(self):
        isbn = self._tanya("ISBN")
        jumlah = self._tanya_angka("Jumlah tambahan")
        self._penampil.tampilkan_hasil(self._layanan.tambah_stok(isbn, jumlah))

    def _cek_denda(self):
        k = self._layanan.kebijakan_denda
        if hasattr(k, "lama_pinjam_hari"):
            self._penampil.tampilkan_info(
                f"Lama pinjam {k.lama_pinjam_hari} hari, denda "
                f"{format_rupiah(k.tarif_per_hari)} per hari keterlambatan")
        id_anggota = self._tanya("ID anggota (kosongkan = semua)").strip()
        self._penampil.tampilkan_denda("Daftar denda",
                                       self._layanan.daftar_denda(id_anggota or None))

    # ----- loop utama -----
    def _tampilkan_menu(self):
        print("\n===== SISTEM PEMINJAMAN BUKU PERPUSTAKAAN =====")
        for kode, (nama, _) in self._aksi.items():
            print(f"{kode}. {nama}")
        print("0. Keluar")

    def jalankan(self):
        while True:
            self._tampilkan_menu()
            try:
                pilihan = self._input("Pilih menu: ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\nProgram dihentikan.")
                break
            if pilihan == "0":
                print("Terima kasih. Program selesai.")
                break
            if pilihan not in self._aksi:
                print(f"[GAGAL] Menu '{pilihan}' tidak tersedia")
                continue

            nama, aksi = self._aksi[pilihan]
            print(f"\n>> {nama}")
            self._petunjuk_tampil = False
            try:
                aksi()
            except BatalInput:
                print("\n[BATAL] Kembali ke menu utama.")
            except EOFError:
                print("\nProgram dihentikan.")
                break
