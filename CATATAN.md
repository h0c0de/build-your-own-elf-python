# Catatan — Build 45: Parser ELF 64-bit

## Konsep inti

- **Tiga lapisan penunjuk.** Header berkas menunjuk dua tabel
  (program header untuk *memuat*, section header untuk *menaut*);
  nama seksi tidak disimpan di header seksinya melainkan sebagai
  offset ke satu seksi khusus (shstrtab); nama simbol pun offset ke
  strtab yang ditunjuk bidang `sh_link` tabel simbolnya. Parser ELF
  pada dasarnya adalah latihan mengikuti penunjuk dengan aman.
- **Penomoran diperluas** menaruh nilai yang tidak muat di bidang
  16-bit ke seksi 0: jumlah seksi nyata di `sh_size`, jumlah segmen
  PN_XNUM di `sh_info`, indeks shstrtab SHN_XINDEX di `sh_link`.
  Didukung penuh walau biner uji tidak memicunya.
- **Seksi != segmen.** Satu segmen LOAD biasanya memuat banyak
  seksi; NOBITS (.bss) menempati memori tanpa menempati berkas —
  `Seksi.isi()` mengembalikannya sebagai byte kosong, bukan irisan
  berkas yang salah alamat.

## Temuan

- **readelf berbohong dengan sopan di tiga tempat** (semua di sisi
  uji, implementasi benar sejak awal): (1) kolom nama seksi nol
  kosong sehingga pengurai naif membaca jenisnya sebagai nama;
  (2) simbol SECTION ditampilkan dengan *nama seksinya* padahal
  st_name-nya 0; (3) akhiran `@VERSI` ditampilkan hanya untuk
  dynsym, sedangkan .strtab symtab pada toolchain gcc/PIE ini ikut
  menyimpannya — perbandingan menormalkan kedua sisi.
- Bendera segmen readelf dapat berisi spasi ("R E") — pengurai
  keluaran teks harus mengharapkannya; format binernya sendiri
  tidak punya masalah ini. Pelajaran berulang seri ini: wasit teks
  selalu lebih rapuh daripada format yang diujinya.
- `gcc -O1` melipat variabel statis `rahasia_lokal` menjadi konstanta
  dan menghapus simbolnya dari symtab; biner uji dikompilasi ulang
  dengan -O0 supaya simbol tangan yang diuji benar-benar ada.

## Di luar lingkup

- ELF32 dan big-endian — ditolak jelas; kerangkanya sama, ukuran
  struct-nya berbeda.
- Relokasi (RELA/REL), entri DYNAMIC yang ditafsirkan, dan DWARF —
  parser ini berhenti di header, seksi, dan simbol.
- Menulis/mengubah ELF — baca-saja secara sengaja.
