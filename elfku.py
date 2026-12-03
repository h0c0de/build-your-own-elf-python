"""Parser ELF 64-bit dari nol — build 45 seri build-your-own-x.

Mengikuti System V gABI: header berkas (Ehdr), program header
(Phdr), section header (Shdr) dengan nama dari section-header
string table, dan tabel simbol SHT_SYMTAB / SHT_DYNSYM dengan nama
dari string table tertautnya. Penomoran diperluas didukung:
e_shnum=0 -> jumlah nyata di sh_size seksi 0; e_phnum=PN_XNUM ->
sh_info seksi 0; e_shstrndx=SHN_XINDEX -> sh_link seksi 0.

Lingkup: ELF64 little-endian (kelas dan urutan byte lain ditolak
dengan GalatELF yang jelas). Ini parser baca-saja untuk belajar dan
inspeksi — bukan linker.
"""

import struct

__all__ = ["GalatELF", "ELF", "muat"]


class GalatELF(ValueError):
    """Berkas bukan ELF64-LE yang didukung, atau terpotong/rusak."""


_JENIS_BERKAS = {0: "NONE", 1: "REL", 2: "EXEC", 3: "DYN", 4: "CORE"}
_JENIS_SEGMEN = {
    0: "NULL", 1: "LOAD", 2: "DYNAMIC", 3: "INTERP", 4: "NOTE",
    5: "SHLIB", 6: "PHDR", 7: "TLS",
    0x6474E550: "GNU_EH_FRAME", 0x6474E551: "GNU_STACK",
    0x6474E552: "GNU_RELRO", 0x6474E553: "GNU_PROPERTY",
    0x6474E554: "GNU_SFRAME",
}
_JENIS_SEKSI = {
    0: "NULL", 1: "PROGBITS", 2: "SYMTAB", 3: "STRTAB", 4: "RELA",
    5: "HASH", 6: "DYNAMIC", 7: "NOTE", 8: "NOBITS", 9: "REL",
    10: "SHLIB", 11: "DYNSYM", 14: "INIT_ARRAY", 15: "FINI_ARRAY",
    16: "PREINIT_ARRAY", 17: "GROUP", 18: "SYMTAB_SHNDX",
    19: "RELACOUNT", 0x6FFFFFF6: "GNU_HASH", 0x6FFFFFFF: "VERSYM",
    0x6FFFFFFE: "VERNEED", 0x6FFFFFFD: "VERDEF",
}
_IKATAN = {0: "LOCAL", 1: "GLOBAL", 2: "WEAK", 10: "GNU_UNIQUE"}
_JENIS_SIMBOL = {0: "NOTYPE", 1: "OBJECT", 2: "FUNC", 3: "SECTION",
                 4: "FILE", 5: "COMMON", 6: "TLS", 7: "GNU_IFUNC"}


def _nama_tabel(tabel, offset):
    """String berakhir-NUL dari string table pada offset."""
    if offset >= len(tabel):
        return ""
    akhir = tabel.find(b"\x00", offset)
    if akhir < 0:
        akhir = len(tabel)
    return tabel[offset:akhir].decode("utf-8", "replace")


class Seksi:
    __slots__ = ("nama", "jenis", "jenis_nama", "bendera", "alamat",
                 "offset", "ukuran", "tautan", "info", "rata",
                 "ukuran_entri", "_data")

    def isi(self):
        """Byte isi seksi (NOBITS tidak menempati berkas -> kosong)."""
        if self.jenis_nama == "NOBITS":
            return b""
        return self._data[self.offset:self.offset + self.ukuran]


class Simbol:
    __slots__ = ("nama", "nilai", "ukuran", "ikatan", "jenis",
                 "indeks_seksi", "visibilitas")


class ELF:
    def __init__(self, data):
        data = bytes(data)
        if len(data) < 64 or data[:4] != b"\x7fELF":
            raise GalatELF("bukan berkas ELF")
        if data[4] != 2:
            raise GalatELF("hanya ELF64 yang didukung")
        if data[5] != 1:
            raise GalatELF("hanya little-endian yang didukung")
        self._data = data
        self.osabi = data[7]
        (self.jenis, self.mesin, self.versi, self.titik_masuk,
         self._phoff, self._shoff, self.bendera, self.ukuran_header,
         self.ukuran_ph, self._phnum_kasar, self.ukuran_sh,
         self._shnum_kasar, self._shstrndx_kasar) = struct.unpack_from(
            "<HHIQQQIHHHHHH", data, 16)
        self.jenis_nama = _JENIS_BERKAS.get(self.jenis, str(self.jenis))
        self._baca_seksi()
        self._baca_segmen()

    # -- seksi -------------------------------------------------------
    def _shdr(self, indeks):
        off = self._shoff + indeks * self.ukuran_sh
        if off + 64 > len(self._data):
            raise GalatELF("section header di luar berkas")
        return struct.unpack_from("<IIQQQQIIQQ", self._data, off)

    def _baca_seksi(self):
        self.seksi = []
        if self._shoff == 0:
            self.jumlah_segmen = self._phnum_kasar
            return
        mentah = [self._shdr(i) for i in range(
            max(1, min(self._shnum_kasar, 0xFF00)))] \
            if self._shnum_kasar else [self._shdr(0)]
        jumlah = self._shnum_kasar or mentah[0][5]      # sh_size s.0
        shstrndx = self._shstrndx_kasar
        if shstrndx == 0xFFFF:                          # SHN_XINDEX
            shstrndx = mentah[0][6]                     # sh_link s.0
        self.jumlah_segmen = self._phnum_kasar
        if self.jumlah_segmen == 0xFFFF:                # PN_XNUM
            self.jumlah_segmen = mentah[0][7]           # sh_info s.0
        mentah = [self._shdr(i) for i in range(jumlah)]
        tabel_nama = b""
        if 0 < shstrndx < len(mentah):
            s = mentah[shstrndx]
            tabel_nama = self._data[s[4]:s[4] + s[5]]
        for m in mentah:
            s = Seksi()
            (nama_off, s.jenis, s.bendera, s.alamat, s.offset,
             s.ukuran, s.tautan, s.info, s.rata,
             s.ukuran_entri) = m
            s.jenis_nama = _JENIS_SEKSI.get(s.jenis, str(s.jenis))
            s.nama = _nama_tabel(tabel_nama, nama_off)
            s._data = self._data
            self.seksi.append(s)

    def seksi_bernama(self, nama):
        for s in self.seksi:
            if s.nama == nama:
                return s
        return None

    # -- segmen ------------------------------------------------------
    def _baca_segmen(self):
        self.segmen = []
        for i in range(self.jumlah_segmen):
            off = self._phoff + i * self.ukuran_ph
            if off + 56 > len(self._data):
                raise GalatELF("program header di luar berkas")
            (jenis, bendera, offset, vaddr, paddr, filesz, memsz,
             align) = struct.unpack_from("<IIQQQQQQ", self._data, off)
            self.segmen.append({
                "jenis": _JENIS_SEGMEN.get(jenis, hex(jenis)),
                "bendera": bendera, "offset": offset,
                "vaddr": vaddr, "paddr": paddr, "filesz": filesz,
                "memsz": memsz, "align": align})

    # -- simbol ------------------------------------------------------
    def simbol(self, nama_tabel=".symtab"):
        """Daftar Simbol dari seksi tabel simbol bernama itu
        (bawaan .symtab; pakai '.dynsym' untuk tabel dinamis)."""
        tabel = self.seksi_bernama(nama_tabel)
        if tabel is None:
            return []
        if not (0 < tabel.tautan < len(self.seksi)):
            raise GalatELF("tautan strtab simbol tidak sah")
        strtab = self.seksi[tabel.tautan].isi()
        hasil = []
        berkas = tabel.isi()
        for off in range(0, len(berkas) - 23, 24):
            (nama_off, info, other, shndx, nilai,
             ukuran) = struct.unpack_from("<IBBHQQ", berkas, off)
            s = Simbol()
            s.nama = _nama_tabel(strtab, nama_off)
            s.ikatan = _IKATAN.get(info >> 4, str(info >> 4))
            s.jenis = _JENIS_SIMBOL.get(info & 0xF, str(info & 0xF))
            s.visibilitas = other & 0x3
            s.indeks_seksi = shndx
            s.nilai = nilai
            s.ukuran = ukuran
            hasil.append(s)
        return hasil


def muat(data):
    """Parse byte ELF -> objek ELF."""
    return ELF(data)
