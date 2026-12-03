# Build Your Own ELF Parser (64-bit)

Parser format berkas ELF dari nol dengan Python, mengikuti System V
gABI: header berkas, program header, section header dengan nama
dari shstrtab, dan tabel simbol (symtab + dynsym) dengan nama dari
strtab tertaut — termasuk penomoran diperluas (PN_XNUM,
SHN_XINDEX, jumlah seksi nol). Baca-saja, ELF64 little-endian.

Bagian dari seri *build-your-own-x* (build ke-45).

## Isi

- `elfku.py` — implementasinya: `muat(data) -> ELF` dengan
  `.segmen`, `.seksi` (objek `Seksi` ber-`.isi()`), dan `.simbol()`.
- `uji_bersama.py` — pembantu wasit: menjalankan `readelf` dan
  mem-parse keluarannya.
- `uji_irisan1.py` — header + program header vs readelf.
- `uji_irisan2.py` — semua section header vs readelf.
- `uji_irisan3.py` — symtab + dynsym vs readelf.
- `CATATAN.md` — konsep inti dan temuan.
- `RENCANA.md` — rencana irisan dan pagar selesai.

## Bukti

- **32 cek, semua lulus** — setiap bidang header, segmen, seksi,
  dan simbol pada tiga berkas nyata (eksekutabel PIE, pustaka
  bersama, objek .o — dikompilasi gcc dari sumber di `../elf-ref/`)
  identik dengan keluaran `readelf`, alat rujukan semua orang.

## Menjalankan uji

```
# siapkan biner uji (sekali):
cd ../elf-ref
gcc -O0 -o halo halo.c
gcc -O0 -shared -fPIC -o libkecil.so kecil.c
gcc -O0 -c -o objek.o halo.c
cd ../elf-python

python3 uji_irisan1.py
python3 uji_irisan2.py
python3 uji_irisan3.py
```

## Contoh pakai

```
from elfku import muat

elf = muat(open("/bin/ls", "rb").read())
print(elf.jenis_nama, hex(elf.titik_masuk))
for s in elf.seksi:
    print(s.nama, s.jenis_nama, s.ukuran)
for sim in elf.simbol(".dynsym"):
    print(sim.nama, sim.jenis, sim.ikatan)
```
