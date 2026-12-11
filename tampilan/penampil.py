from services.layanan_perpustakaan import format_rupiah


class PenampilPesan:
    def tampilkan_hasil(self, hasil):
        label = "[BERHASIL]" if hasil.berhasil else "[GAGAL]"
        print(f"{label} {hasil.pesan}")

    def tampilkan_info(self, pesan):
        print(pesan)


class PenampilDaftar:
    def tampilkan_daftar(self, judul, data):
        print(f"\n--- {judul} ({len(data)} data) ---")
        if not data:
            print("Belum ada data.")
            return
        for i, item in enumerate(data, 1):
            if hasattr(item, "isbn"):
                print(f"{i}. {item.isbn} | {item.judul} | {item.penulis} | "
                      f"stok {item.stok_tersedia}/{item.stok} | {item.status}")
            elif hasattr(item, "id_anggota"):
                print(f"{i}. {item.id_anggota} | {item.nama} | {item.kontak or '-'}")
            else:
                denda = format_rupiah(item.denda) if item.denda else "-"
                print(f"{i}. {item.id_transaksi} | {item.anggota.nama} | {item.buku.judul} | "
                      f"pinjam {item.tanggal_pinjam} | tempo {item.jatuh_tempo} | "
                      f"kembali {item.tanggal_kembali or '-'} | denda {denda} | {item.status}")


class KonsolPenampil(PenampilPesan, PenampilDaftar):
    pass
