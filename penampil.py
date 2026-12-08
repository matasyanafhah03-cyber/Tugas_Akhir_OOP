from denda import format_rupiah


class PenampilPesan:
    def tampilkan_hasil(self, hasil):
        label = "[BERHASIL]" if hasil.berhasil else "[GAGAL]"
        print(f"{label} {hasil.pesan}")

    def tampilkan_info(self, pesan):
        print(f"[INFO] {pesan}")


class PenampilDaftar:
    def tampilkan_daftar(self, judul, data):
        print(f"\n--- {judul} ({len(data)} data) ---")
        if not data:
            print("Belum ada data.")
            return
        for i, item in enumerate(data, 1):
            if hasattr(item, "isbn"):
                print(f"{i}. {item.isbn} | {item.judul} | {item.penulis} | "
                      f"stok {item.jumlah_tersedia}/{item.jumlah_total} tersedia")
            elif hasattr(item, "id_anggota"):
                print(f"{i}. {item.id_anggota} | {item.nama} | {item.kontak}")
            else:
                print(f"{i}. {item.id_transaksi} | {item.anggota.nama} | "
                      f"{item.buku.judul} | pinjam {item.tanggal_pinjam} | "
                      f"tempo {item.jatuh_tempo} | kembali {item.tanggal_kembali or '-'} | "
                      f"{item.status} | denda {format_rupiah(item.denda)}")


class PenampilDenda:
    def tampilkan_denda(self, judul, data):
        print(f"\n--- {judul} ({len(data)} data) ---")
        if not data:
            print("Tidak ada denda.")
            return
        for i, info in enumerate(data, 1):
            t = info.transaksi
            print(f"{i}. {t.id_transaksi} | {t.anggota.nama} | {t.buku.judul} | "
                  f"tempo {t.jatuh_tempo} | terlambat {info.hari_terlambat} hari | "
                  f"{format_rupiah(info.denda)} | {info.keterangan}")
        print(f"Total denda: {format_rupiah(sum(d.denda for d in data))}")


class KonsolPenampil(PenampilPesan, PenampilDaftar, PenampilDenda):
    pass
