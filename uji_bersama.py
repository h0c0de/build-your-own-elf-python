"""Pembantu bersama: menjalankan readelf (wasit) dan mem-parse
keluarannya menjadi struktur yang bisa dibandingkan."""
import os
import re
import subprocess

REF = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "..", "elf-ref")
BERKAS = {nama: os.path.join(REF, nama)
          for nama in ("halo", "libkecil.so", "objek.o")}


def readelf(path, *opsi):
    hasil = subprocess.run(["readelf", "-W", *opsi, path],
                           capture_output=True, text=True)
    assert hasil.returncode == 0, hasil.stderr
    return hasil.stdout


def parse_header(path):
    out = readelf(path, "-h")
    cari = lambda pola: re.search(pola, out).group(1)
    return {
        "jenis": cari(r"Type:\s+(\w+)"),
        "mesin": cari(r"Machine:\s+(.+)").strip(),
        "titik_masuk": int(cari(r"Entry point address:\s+0x([0-9a-f]+)"),
                           16),
        "jumlah_segmen": int(cari(r"Number of program headers:\s+(\d+)")),
        "jumlah_seksi": int(cari(r"Number of section headers:\s+(\d+)")),
    }


def parse_segmen(path):
    out = readelf(path, "-l")
    hasil = []
    for baris in out.splitlines():
        m = re.match(r"\s+(\S+)\s+0x([0-9a-f]+)\s+0x([0-9a-f]+)\s+"
                     r"0x([0-9a-f]+)\s+0x([0-9a-f]+)\s+0x([0-9a-f]+)\s+"
                     r"[RWE ]*0x[0-9a-f]+", baris)
        if m:
            hasil.append({
                "jenis": m.group(1),
                "offset": int(m.group(2), 16),
                "vaddr": int(m.group(3), 16),
                "filesz": int(m.group(5), 16),
                "memsz": int(m.group(6), 16)})
    return hasil


def parse_seksi(path):
    out = readelf(path, "-S")
    hasil = {}
    for baris in out.splitlines():
        m = re.match(r"\s+\[\s*\d+\]\s+(\S*)\s+(\S+)\s+([0-9a-f]+)\s+"
                     r"([0-9a-f]+)\s+([0-9a-f]+)", baris)
        if m:
            nama, jenis = m.group(1), m.group(2)
            if re.fullmatch(r"[0-9a-f]+", jenis):
                # Baris seksi nol: kolom nama kosong, token pertama
                # sebenarnya jenisnya.
                nama, jenis = "", nama
            hasil[nama] = {
                "jenis": jenis,
                "alamat": int(m.group(3), 16),
                "offset": int(m.group(4), 16),
                "ukuran": int(m.group(5), 16)}
    return hasil


def parse_simbol(path, tabel=None):
    """Simbol dari keluaran readelf -s; bila `tabel` diberikan
    ('.symtab'/'.dynsym'), hanya tabel itu yang diambil — readelf
    memisahkannya dengan tajuk "Symbol table '<nama>'". Nama
    dinormalkan: akhiran @VERSI dibuang di kedua sisi, karena
    readelf menampilkannya hanya untuk dynsym sedangkan .strtab
    symtab pada toolchain ini ikut menyimpannya."""
    out = readelf(path, "-s")
    if tabel:
        m = re.search(r"Symbol table '%s'.*?\n(.*?)(?=\nSymbol table |\Z)"
                      % re.escape(tabel), out, re.S)
        out = m.group(1) if m else ""
    hasil = []
    for baris in out.splitlines():
        m = re.match(r"\s+\d+:\s+([0-9a-f]+)\s+(\d+)\s+(\S+)\s+(\S+)\s+"
                     r"\S+\s+\S+(?:\s+(\S+))?", baris)
        if m:
            nama = (m.group(5) or "").split("@")[0]
            hasil.append({
                "nilai": int(m.group(1), 16),
                "ukuran": int(m.group(2)),
                "jenis": m.group(3),
                "ikatan": m.group(4),
                "nama": nama})
    return hasil
