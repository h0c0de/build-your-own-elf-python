"""Irisan 1: header berkas + program header vs readelf, pada tiga
biner nyata hasil kompilasi gcc di elf-ref/."""
import elfku
from uji_bersama import BERKAS, parse_header, parse_segmen

lulus = 0


def cek(kondisi, pesan):
    global lulus
    assert kondisi, pesan
    lulus += 1
    print("  ok:", pesan)


for nama, path in BERKAS.items():
    elf = elfku.muat(open(path, "rb").read())
    wasit = parse_header(path)
    cek(elf.jenis_nama == wasit["jenis"],
        f"{nama}: jenis {elf.jenis_nama} == readelf")
    cek(elf.titik_masuk == wasit["titik_masuk"],
        f"{nama}: titik masuk == readelf")
    cek(len(elf.segmen) == wasit["jumlah_segmen"],
        f"{nama}: jumlah program header == readelf")
    cek(len(elf.seksi) == wasit["jumlah_seksi"],
        f"{nama}: jumlah seksi == readelf")
    segmen_wasit = parse_segmen(path)
    sama = all(
        s["jenis"] == w["jenis"] and s["offset"] == w["offset"] and
        s["vaddr"] == w["vaddr"] and s["filesz"] == w["filesz"] and
        s["memsz"] == w["memsz"]
        for s, w in zip(elf.segmen, segmen_wasit)) and \
        len(segmen_wasit) == len(elf.segmen)
    cek(sama, f"{nama}: semua program header identik readelf")

# Penolakan format di luar lingkup.
for data, nama in ((b"bukan elf sama sekali........", "non-ELF"),
                   (b"\x7fELF\x01\x01\x01" + b"\x00" * 60, "ELF32")):
    try:
        elfku.muat(data)
        cek(False, f"{nama} harus ditolak")
    except elfku.GalatELF:
        cek(True, f"{nama} ditolak dengan GalatELF")

print(f"IRISAN 1 LULUS: {lulus} cek")
