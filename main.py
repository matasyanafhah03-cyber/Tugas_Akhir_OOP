"""Composition root: satu-satunya tempat objek konkret dirakit (DIP)."""
import sys
from datetime import date

from aturan.aturan_peminjaman import aturan_bawaan
from aturan.kebijakan_denda import DendaPerHari
from repositories.database import Database
from repositories.memori import (MemoriRepositoriBuku, MemoriRepositoriAnggota,
                                 MemoriRepositoriTransaksi)
from repositories.sqlite_repo import (SQLiteRepositoriBuku, SQLiteRepositoriAnggota,
                                      SQLiteRepositoriTransaksi)
from services.layanan_perpustakaan import LayananPerpustakaan
from tampilan.menu_cli import MenuCLI
from tampilan.penampil import KonsolPenampil
from tampilan.web_server import WebPerpustakaan

LAMA_PINJAM_HARI = 7
TARIF_DENDA_PER_HARI = 1000


def _rakit(repo_buku, repo_anggota, repo_transaksi, **opsi):
    return LayananPerpustakaan(repo_buku, repo_anggota, repo_transaksi, aturan_bawaan(),
                               kebijakan_denda=DendaPerHari(TARIF_DENDA_PER_HARI),
                               lama_pinjam=LAMA_PINJAM_HARI, **opsi)


def buat_layanan_sqlite(path_db="data/perpustakaan.db", **opsi):
    db = Database(path_db)
    repo_buku = SQLiteRepositoriBuku(db)
    repo_anggota = SQLiteRepositoriAnggota(db)
    repo_transaksi = SQLiteRepositoriTransaksi(db, repo_buku, repo_anggota)
    return _rakit(repo_buku, repo_anggota, repo_transaksi, **opsi)


def buat_layanan_memori(**opsi):
    return _rakit(MemoriRepositoriBuku(), MemoriRepositoriAnggota(),
                  MemoriRepositoriTransaksi(), **opsi)


def isi_data_contoh(layanan):
    layanan.tambah_buku("978-602-0001-01-1", "Dasar Pemrograman Python", "Andi Pratama", 2)
    layanan.tambah_buku("978-602-0001-02-8", "Pemrograman Berorientasi Objek", "Siti Rahmawati", 1)
    layanan.tambah_buku("978-602-0001-03-5", "Struktur Data dengan Python", "Budi Santoso", 3)
    layanan.tambah_anggota("A001", "Matasya Nafhah Defrizal", "0815-5555-6666")
    layanan.tambah_anggota("A002", "Revian Bagas Maulana", "0812-1111-2222")
    layanan.tambah_anggota("A003", "Keysha Mecca Alfarabi", "0813-3333-4444")


def _baca_tanggal_demo(argv):
    """--tanggal=YYYY-MM-DD menyimulasikan 'hari ini' (untuk demo denda)."""
    for arg in argv:
        if arg.startswith("--tanggal="):
            tanggal = date.fromisoformat(arg.split("=", 1)[1])
            print(f"[MODE DEMO] Tanggal hari ini disimulasikan: {tanggal}")
            return {"hari_ini": lambda: tanggal}
    return {}


def main(argv):
    opsi = _baca_tanggal_demo(argv)
    layanan = buat_layanan_memori(**opsi) if "--memori" in argv else buat_layanan_sqlite(**opsi)
    if "--kosong" not in argv and not layanan.daftar_buku() and not layanan.daftar_anggota():
        isi_data_contoh(layanan)
    # objek layanan yang sama diberikan sebagai tiga kontrak terpisah (ISP)
    if "--web" in argv:
        hari_ini = opsi.get("hari_ini", date.today)
        WebPerpustakaan(layanan, layanan, layanan, hari_ini).jalankan(port=8000)
    else:
        MenuCLI(layanan, layanan, layanan, KonsolPenampil()).jalankan()


if __name__ == "__main__":
    main(sys.argv[1:])
