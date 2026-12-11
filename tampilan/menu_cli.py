class InputDibatalkan(Exception):
    """Dilempar saat petugas mengetik 'batal' di tengah pengisian data."""


class MenuCLI:
    KATA_BATAL = "batal"

    def __init__(self, katalog, keanggotaan, transaksi, penampil, baca=input):
        # ISP + DIP: hanya bergantung pada tiga kontrak layanan kecil
        self._katalog = katalog
        self._keanggotaan = keanggotaan
        self._transaksi = transaksi
        self._penampil = penampil
        self._baca = baca

    def _tanya(self, label):
        nilai = self._baca(label).strip()
        if nilai.lower() == self.KATA_BATAL:
            raise InputDibatalkan()
        return nilai

    def _tampilkan_menu(self):
        print("\n===== SISTEM PEMINJAMAN BUKU PERPUSTAKAAN =====")
        print("1. Tambah buku          7. Pinjam buku")
        print("2. Lihat katalog        8. Kembalikan buku")
        print("3. Cari buku            9. Riwayat transaksi")
        print("4. Cek ketersediaan    10. Riwayat per anggota")
        print("5. Tambah anggota      11. Transaksi aktif")
        print("6. Lihat anggota       12. Tambah stok buku")
        print("0. Keluar")
        print("(Saat mengisi data, ketik 'batal' untuk kembali ke menu)")

    def jalankan(self):
        while True:
            try:
                self._tampilkan_menu()
                pilihan = self._baca("Pilih menu: ").strip()
                if pilihan == "0":
                    print("Terima kasih. Program selesai.")
                    break
                self._proses(pilihan)
            except InputDibatalkan:
                self._penampil.tampilkan_info("[BATAL] Input dibatalkan, kembali ke menu utama.")
            except (EOFError, KeyboardInterrupt):
                print("\nProgram dihentikan.")
                break

    def _proses(self, pilihan):
        p, t = self._penampil, self._tanya
        if pilihan == "1":
            p.tampilkan_hasil(self._katalog.tambah_buku(
                t("ISBN: "), t("Judul: "), t("Penulis: "), t("Jumlah eksemplar: ")))
        elif pilihan == "2":
            p.tampilkan_daftar("Katalog buku", self._katalog.daftar_buku())
        elif pilihan == "3":
            p.tampilkan_daftar("Hasil pencarian", self._katalog.cari_buku(t("Kata kunci: ")))
        elif pilihan == "4":
            p.tampilkan_hasil(self._katalog.cek_ketersediaan(t("ISBN: ")))
        elif pilihan == "5":
            p.tampilkan_hasil(self._keanggotaan.tambah_anggota(
                t("ID anggota: "), t("Nama: "), t("Kontak: ")))
        elif pilihan == "6":
            p.tampilkan_daftar("Daftar anggota", self._keanggotaan.daftar_anggota())
        elif pilihan == "7":
            p.tampilkan_hasil(self._transaksi.catat_peminjaman(t("ID anggota: "), t("ISBN buku: ")))
        elif pilihan == "8":
            p.tampilkan_hasil(self._transaksi.kembalikan_buku(t("ID transaksi: ")))
        elif pilihan == "9":
            p.tampilkan_daftar("Riwayat transaksi", self._transaksi.riwayat_transaksi())
        elif pilihan == "10":
            p.tampilkan_daftar("Riwayat anggota", self._transaksi.riwayat_anggota(t("ID anggota: ")))
        elif pilihan == "11":
            p.tampilkan_daftar("Transaksi aktif", self._transaksi.transaksi_aktif())
        elif pilihan == "12":
            p.tampilkan_hasil(self._katalog.tambah_stok(t("ISBN: "), t("Jumlah tambahan: ")))
        else:
            print(f"[GAGAL] Menu '{pilihan}' tidak tersedia")
