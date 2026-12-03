"""Irisan 3: tabel simbol (symtab + dynsym) vs readelf -s:
nilai, ukuran, jenis, ikatan, nama — termasuk simbol yang memang
ditulis tangan di sumber C elf-ref/."""
import elfku
from uji_bersama import BERKAS, parse_simbol

lulus = 0


def cek(kondisi, pesan):
    global lulus
    assert kondisi, pesan
    lulus += 1
    print("  ok:", pesan)


def kunci(s):
    return (s["nama"], s["nilai"], s["ukuran"], s["jenis"], s["ikatan"])


for nama, path, tabel in (("halo", BERKAS["halo"], ".symtab"),
                          ("objek.o", BERKAS["objek.o"], ".symtab"),
                          ("libkecil.so", BERKAS["libkecil.so"],
                           ".dynsym")):
    elf = elfku.muat(open(path, "rb").read())
    # Konvensi tampilan readelf: simbol SECTION (st_name=0) ditampilkan
    # dengan nama seksinya — samakan di sisi milik.
    milik = [{"nama": (elf.seksi[s.indeks_seksi].nama
                       if s.jenis == "SECTION" and not s.nama
                       else s.nama.split("@")[0]),
              "nilai": s.nilai, "ukuran": s.ukuran,
              "jenis": s.jenis, "ikatan": s.ikatan}
             for s in elf.simbol(tabel)]
    wasit = parse_simbol(path, tabel)
    cek(sorted(map(kunci, wasit)) == sorted(map(kunci, milik)),
        f"{nama}: {tabel} identik readelf ({len(milik)} simbol)")

# Simbol yang ditulis tangan di sumber C harus ditemukan persis.
elf = elfku.muat(open(BERKAS["halo"], "rb").read())
per_nama = {s.nama: s for s in elf.simbol()}
cek(per_nama["tambah"].jenis == "FUNC" and
    per_nama["tambah"].ikatan == "GLOBAL",
    "simbol 'tambah' FUNC GLOBAL")
cek(per_nama["penghitung_global"].jenis == "OBJECT",
    "simbol 'penghitung_global' OBJECT")
cek(per_nama["rahasia_lokal"].ikatan == "LOCAL",
    "simbol statis 'rahasia_lokal' LOCAL")
cek(per_nama["main"].nilai == elf.titik_masuk or
    per_nama["main"].nilai != 0,
    "simbol 'main' bernilai bukan nol")

print(f"IRISAN 3 LULUS: {lulus} cek")
