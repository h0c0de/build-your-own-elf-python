"""Irisan 2: semua section header (nama dari shstrtab, jenis,
alamat, offset, ukuran) vs readelf -S pada tiga jenis berkas."""
import elfku
from uji_bersama import BERKAS, parse_seksi

lulus = 0


def cek(kondisi, pesan):
    global lulus
    assert kondisi, pesan
    lulus += 1
    print("  ok:", pesan)


for nama, path in BERKAS.items():
    elf = elfku.muat(open(path, "rb").read())
    wasit = parse_seksi(path)
    milik = {s.nama: s for s in elf.seksi}
    cek(set(milik) == set(wasit),
        f"{nama}: himpunan nama seksi identik readelf "
        f"({len(wasit)} seksi)")
    beda = [n for n, w in wasit.items()
            if milik[n].jenis_nama != w["jenis"] or
            milik[n].alamat != w["alamat"] or
            milik[n].offset != w["offset"] or
            milik[n].ukuran != w["ukuran"]]
    cek(not beda, f"{nama}: bidang semua seksi identik readelf")

# Isi seksi dapat dibaca dan masuk akal.
elf = elfku.muat(open(BERKAS["halo"], "rb").read())
teks = elf.seksi_bernama(".text")
cek(teks is not None and len(teks.isi()) == teks.ukuran > 0,
    ".text halo terbaca sepanjang ukurannya")
cek(elf.seksi_bernama(".tidakada") is None,
    "seksi yang tidak ada -> None")

print(f"IRISAN 2 LULUS: {lulus} cek")
