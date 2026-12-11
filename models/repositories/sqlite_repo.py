from datetime import date

from models.anggota import Anggota
from models.buku import Buku
from models.peminjaman import Peminjaman
from repositories.kontrak import RepositoriBuku, RepositoriAnggota, RepositoriTransaksi


def _ke_tanggal(teks):
    return date.fromisoformat(teks) if teks else None


def _ke_teks(tanggal):
    return tanggal.isoformat() if isinstance(tanggal, date) else tanggal


class SQLiteRepositoriBuku(RepositoriBuku):
    def __init__(self, database):
        self._db = database

    def simpan(self, buku):
        with self._db.koneksi() as conn:
            conn.execute("""
                INSERT INTO buku (isbn, judul, penulis, stok, stok_tersedia)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(isbn) DO UPDATE SET
                    judul = excluded.judul,
                    penulis = excluded.penulis,
                    stok = excluded.stok,
                    stok_tersedia = excluded.stok_tersedia
            """, (buku.isbn, buku.judul, buku.penulis, buku.stok, buku.stok_tersedia))

    def cari_isbn(self, isbn):
        if not isbn or not isbn.strip():
            return None
        with self._db.koneksi() as conn:
            baris = conn.execute(
                "SELECT isbn, judul, penulis, stok, stok_tersedia FROM buku WHERE isbn = ?",
                (isbn.strip(),)).fetchone()
        return Buku(*baris) if baris else None

    def semua(self):
        with self._db.koneksi() as conn:
            daftar = conn.execute(
                "SELECT isbn, judul, penulis, stok, stok_tersedia FROM buku ORDER BY judul"
            ).fetchall()
        return [Buku(*baris) for baris in daftar]


class SQLiteRepositoriAnggota(RepositoriAnggota):
    def __init__(self, database):
        self._db = database

    def simpan(self, anggota):
        with self._db.koneksi() as conn:
            conn.execute("""
                INSERT INTO anggota (id_anggota, nama, kontak) VALUES (?, ?, ?)
                ON CONFLICT(id_anggota) DO UPDATE SET
                    nama = excluded.nama, kontak = excluded.kontak
            """, (anggota.id_anggota, anggota.nama, anggota.kontak))

    def cari_id(self, id_anggota):
        if not id_anggota or not id_anggota.strip():
            return None
        with self._db.koneksi() as conn:
            baris = conn.execute(
                "SELECT id_anggota, nama, kontak FROM anggota WHERE id_anggota = ?",
                (id_anggota.strip().upper(),)).fetchone()
        return Anggota(*baris) if baris else None

    def semua(self):
        with self._db.koneksi() as conn:
            daftar = conn.execute(
                "SELECT id_anggota, nama, kontak FROM anggota ORDER BY id_anggota").fetchall()
        return [Anggota(*baris) for baris in daftar]


class SQLiteRepositoriTransaksi(RepositoriTransaksi):
    """Menyimpan ISBN dan ID anggota saja; objek Buku/Anggota diambil dari repositorinya."""

    _KOLOM = ("id_transaksi, id_anggota, isbn, tanggal_pinjam, "
              "jatuh_tempo, tanggal_kembali, denda, status")

    def __init__(self, database, repo_buku, repo_anggota):
        self._db = database
        self._repo_buku = repo_buku
        self._repo_anggota = repo_anggota

    def simpan(self, transaksi):
        with self._db.koneksi() as conn:
            conn.execute(f"""
                INSERT INTO peminjaman ({self._KOLOM}) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(id_transaksi) DO UPDATE SET
                    tanggal_kembali = excluded.tanggal_kembali,
                    denda = excluded.denda,
                    status = excluded.status
            """, (transaksi.id_transaksi, transaksi.anggota.id_anggota, transaksi.buku.isbn,
                  _ke_teks(transaksi.tanggal_pinjam), _ke_teks(transaksi.jatuh_tempo),
                  _ke_teks(transaksi.tanggal_kembali), transaksi.denda, transaksi.status))

    def cari_id(self, id_transaksi):
        if not id_transaksi or not id_transaksi.strip():
            return None
        with self._db.koneksi() as conn:
            baris = conn.execute(
                f"SELECT {self._KOLOM} FROM peminjaman WHERE id_transaksi = ?",
                (id_transaksi.strip().upper(),)).fetchone()
        return self._ke_objek(baris) if baris else None

    def semua(self):
        with self._db.koneksi() as conn:
            daftar = conn.execute(
                f"SELECT {self._KOLOM} FROM peminjaman ORDER BY id_transaksi").fetchall()
        return [t for t in (self._ke_objek(b) for b in daftar) if t is not None]

    def _ke_objek(self, baris):
        id_t, id_a, isbn, tgl_pinjam, jatuh_tempo, tgl_kembali, denda, status = baris
        buku = self._repo_buku.cari_isbn(isbn)
        anggota = self._repo_anggota.cari_id(id_a)
        if buku is None or anggota is None:
            return None
        return Peminjaman.pulihkan(id_t, buku, anggota, _ke_tanggal(tgl_pinjam),
                                   _ke_tanggal(jatuh_tempo), status,
                                   _ke_tanggal(tgl_kembali), denda)
