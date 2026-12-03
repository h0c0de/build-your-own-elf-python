# Rencana — Build 45: Parser ELF 64-bit

Seri build-your-own-x, build ke-45. Panduan = spesifikasi ELF
(System V gABI): header berkas, program header, section header
beserta nama dari shstrtab, dan tabel simbol (symtab + dynsym)
beserta nama dari strtab tertaut — termasuk penomoran diperluas
(PN_XNUM / SHN_XINDEX / jumlah seksi nol). Lingkup: ELF64
little-endian; format lain ditolak dengan jelas.

## Irisan

1. **Header + program header** — semua bidang Ehdr dan Phdr
   dibandingkan terhadap `readelf -h/-l` pada biner nyata.
2. **Seksi** — nama, jenis, alamat, offset, ukuran semua seksi
   dibandingkan terhadap `readelf -S` pada tiga jenis berkas
   (eksekutabel, pustaka bersama, objek .o).
3. **Simbol** — nilai, ukuran, jenis, ikatan, dan nama symtab +
   dynsym dibandingkan terhadap `readelf -s`.

## Pagar selesai

- [x] Irisan 1 lulus uji
- [x] Irisan 2 lulus uji
- [x] Irisan 3 lulus uji
- [x] README + CATATAN lengkap
- [x] Total 32 cek (17+8+7), semua lulus
