"""OptiQueue CLI — penjadwalan pelanggan dengan algoritma greedy SPT.

Aplikasi membaca data pelanggan dari ``pelanggan.csv``, menghitung urutan
pelayanan yang meminimumkan total waktu di dalam sistem, lalu membandingkan
strategi SPT dengan FIFO, LPT, dan exhaustive search.
"""

from __future__ import annotations

import csv
import math
import os
from typing import List, Optional, Sequence

from greedy import (
    HasilJadwal,
    Pelanggan,
    bandingkan_strategi,
    jadwal_spt,
    validasi_pelanggan,
)

CSV_PATH = "pelanggan.csv"
FIELDS = ["kode", "nama", "waktu_layanan"]
BATAS_EXHAUSTIVE = 7
LEBAR_NAMA = 24

DEFAULT_PELANGGAN = [
    ("P1", "Budi", 5.0),
    ("P2", "Siti", 10.0),
    ("P3", "Andi", 3.0),
]


# ---------------------------------------------------------------------------
# Utilitas tampilan
# ---------------------------------------------------------------------------


def format_angka(nilai: float) -> str:
    """Format angka dengan dua angka desimal (titik sebagai pemisah)."""

    return "%.2f" % float(nilai)


def potong_nama(nama: str, maks: int = LEBAR_NAMA) -> str:
    """Potong nama yang terlalu panjang agar tabel tetap rapi."""

    teks = str(nama)
    if len(teks) <= maks:
        return teks
    return teks[: maks - 3] + "..."


def cetak_tabel(
    headers: Sequence[str],
    rows: Sequence[Sequence[object]],
    align: Optional[Sequence[str]] = None,
) -> None:
    """Cetak tabel teks sederhana dengan lebar kolom otomatis."""

    if align is None:
        align = ["<"] * len(headers)

    widths = [len(str(header)) for header in headers]
    for row in rows:
        for index, cell in enumerate(row):
            widths[index] = max(widths[index], len(str(cell)))

    def garis() -> str:
        return "+" + "+".join("-" * (width + 2) for width in widths) + "+"

    def baris(cells: Sequence[object]) -> str:
        bagian = []
        for index, cell in enumerate(cells):
            teks = str(cell)
            bagian.append(" " + format(teks, align[index] + str(widths[index])) + " ")
        return "|" + "|".join(bagian) + "|"

    print(garis())
    print(baris([str(header) for header in headers]))
    print(garis())
    for row in rows:
        print(baris(row))
    print(garis())


# ---------------------------------------------------------------------------
# Lapisan CSV
# ---------------------------------------------------------------------------


def parse_angka(teks: str) -> float:
    """Ubah teks menjadi float; terima titik atau koma desimal.

    Pemisah ribuan tidak didukung. Nilai non-finite ditolak.

    Raises:
        ValueError: jika teks bukan angka valid.
    """

    bersih = str(teks).strip().replace(" ", "")
    if not bersih:
        raise ValueError("Angka tidak boleh kosong.")
    if "," in bersih and "." in bersih:
        raise ValueError("Gunakan titik atau koma desimal, bukan keduanya.")
    if "," in bersih:
        bersih = bersih.replace(",", ".")
    nilai = float(bersih)
    if not math.isfinite(nilai):
        raise ValueError("Angka harus finite.")
    return nilai


def _tulis_default() -> bool:
    """Buat file CSV default (FR-01)."""

    try:
        with open(CSV_PATH, "w", encoding="utf-8", newline="") as berkas:
            writer = csv.writer(berkas)
            writer.writerow(FIELDS)
            for kode, nama, waktu in DEFAULT_PELANGGAN:
                writer.writerow([kode, nama, format_angka(waktu)])
        return True
    except OSError as error:
        print("[!] Gagal membuat %s: %s" % (CSV_PATH, error))
        return False


def muat_pelanggan() -> Optional[List[Pelanggan]]:
    """Baca pelanggan dari CSV.

    Returns:
        Daftar pelanggan, atau ``None`` jika file tidak bisa dibaca / header
        tidak valid (agar pemanggil tidak menimpa data yang rusak).
    """

    if not os.path.exists(CSV_PATH):
        if _tulis_default():
            print("[i] %s belum ada; dataset default dibuat." % CSV_PATH)
        else:
            return None

    try:
        with open(CSV_PATH, "r", encoding="utf-8-sig", newline="") as berkas:
            semua_baris = list(csv.reader(berkas))
    except OSError as error:
        print("[!] Gagal membaca %s: %s" % (CSV_PATH, error))
        return None

    if not semua_baris:
        print("[!] %s kosong. Tambahkan pelanggan terlebih dahulu." % CSV_PATH)
        return []

    header = [kolom.strip().lower() for kolom in semua_baris[0]]
    if header != FIELDS:
        print("[!] Header CSV tidak valid.")
        print("    Harus: " + ",".join(FIELDS))
        return None

    daftar: List[Pelanggan] = []
    terlihat = set()
    dilewati = 0

    for nomor, baris in enumerate(semua_baris[1:], start=2):
        if not baris or all(not kolom.strip() for kolom in baris):
            continue
        if len(baris) < 3:
            dilewati += 1
            print("[!] Baris %d dilewati (kolom kurang)." % nomor)
            continue

        kode = baris[0].strip().upper()
        nama = baris[1].strip()
        teks_waktu = baris[2].strip()

        try:
            waktu = parse_angka(teks_waktu)
            pelanggan = Pelanggan(kode=kode, nama=nama, waktu=waktu)
            validasi_pelanggan(pelanggan)
            if kode in terlihat:
                raise ValueError("kode duplikat: %s" % kode)
            terlihat.add(kode)
            daftar.append(pelanggan)
        except (TypeError, ValueError) as error:
            dilewati += 1
            print("[!] Baris %d dilewati (%s)." % (nomor, error))

    if dilewati:
        print("[i] %d baris tidak valid dilewati." % dilewati)

    return daftar


def simpan_pelanggan(daftar: Sequence[Pelanggan]) -> bool:
    """Simpan daftar pelanggan secara atomic (tulis .tmp lalu os.replace)."""

    sementara = CSV_PATH + ".tmp"
    try:
        with open(sementara, "w", encoding="utf-8", newline="") as berkas:
            writer = csv.writer(berkas)
            writer.writerow(FIELDS)
            for pelanggan in daftar:
                writer.writerow(
                    [
                        pelanggan.kode,
                        pelanggan.nama,
                        format_angka(pelanggan.waktu),
                    ]
                )
        os.replace(sementara, CSV_PATH)
        return True
    except OSError as error:
        print("[!] Gagal menyimpan data: %s" % error)
        try:
            if os.path.exists(sementara):
                os.remove(sementara)
        except OSError:
            pass
        return False


# ---------------------------------------------------------------------------
# Menu
# ---------------------------------------------------------------------------


def tampilkan_pelanggan(daftar: Sequence[Pelanggan]) -> None:
    """Tampilkan daftar pelanggan (FR-02)."""

    if not daftar:
        print("[!] Dataset kosong. Tambahkan pelanggan terlebih dahulu.")
        return

    rows = [
        [pelanggan.kode, potong_nama(pelanggan.nama), format_angka(pelanggan.waktu)]
        for pelanggan in daftar
    ]
    print("\n=== DAFTAR PELANGGAN ===")
    cetak_tabel(
        ["Kode", "Nama", "Waktu (menit)"],
        rows,
        ["<", "<", ">"],
    )
    print("[i] Jumlah pelanggan: %d" % len(daftar))


def tambah_pelanggan(daftar: List[Pelanggan]) -> None:
    """Input pelanggan baru lalu simpan (FR-03)."""

    kode = input("Kode pelanggan: ").strip().upper()
    if not kode:
        print("[!] Kode pelanggan tidak boleh kosong.")
        return

    for pelanggan in daftar:
        if pelanggan.kode.strip().upper() == kode:
            print("[!] Kode %s sudah digunakan." % kode)
            return

    nama = input("Nama pelanggan: ").strip()
    if not nama:
        print("[!] Nama pelanggan tidak boleh kosong.")
        return

    try:
        waktu = parse_angka(input("Waktu layanan (menit): "))
        pelanggan = Pelanggan(kode=kode, nama=nama, waktu=waktu)
        validasi_pelanggan(pelanggan)
    except ValueError as error:
        print("[!] %s" % error)
        return

    calon = list(daftar) + [pelanggan]
    if simpan_pelanggan(calon):
        daftar.append(pelanggan)
        print("[+] Pelanggan %s (%s) ditambahkan." % (kode, nama))


def hapus_pelanggan(daftar: List[Pelanggan]) -> None:
    """Hapus pelanggan berdasarkan kode, dengan konfirmasi (FR-07)."""

    if not daftar:
        print("[!] Dataset kosong. Tambahkan pelanggan terlebih dahulu.")
        return

    kode = input("Kode pelanggan yang dihapus: ").strip().upper()
    if not kode:
        print("[!] Kode pelanggan tidak boleh kosong.")
        return

    target = None
    for pelanggan in daftar:
        if pelanggan.kode.strip().upper() == kode:
            target = pelanggan
            break

    if target is None:
        print("[!] Kode %s tidak ditemukan." % kode)
        return

    print("[i] Data yang akan dihapus:")
    cetak_tabel(
        ["Kode", "Nama", "Waktu (menit)"],
        [[target.kode, potong_nama(target.nama), format_angka(target.waktu)]],
        ["<", "<", ">"],
    )

    konfirmasi = input("Hapus %s (%s)? [y/N]: " % (target.kode, target.nama))
    if konfirmasi.strip().lower() not in ("y", "ya"):
        print("[i] Penghapusan dibatalkan.")
        return

    calon = [pelanggan for pelanggan in daftar if pelanggan is not target]
    if simpan_pelanggan(calon):
        daftar[:] = calon
        print("[-] Pelanggan %s (%s) dihapus." % (target.kode, target.nama))


def tampilkan_jadwal(hasil: HasilJadwal) -> None:
    """Cetak tabel hasil satu jadwal."""

    if not hasil.baris:
        print("[!] Dataset kosong.")
        return

    rows = [
        [
            baris.urutan,
            baris.kode,
            potong_nama(baris.nama),
            format_angka(baris.layanan),
            format_angka(baris.mulai),
            format_angka(baris.selesai),
            format_angka(baris.tunggu),
        ]
        for baris in hasil.baris
    ]

    cetak_tabel(
        ["Urutan", "Kode", "Nama", "Layanan", "Mulai", "Selesai", "Tunggu"],
        rows,
        ["<", "<", "<", ">", ">", ">", ">"],
    )
    print("Total waktu di sistem (T) : %s" % format_angka(hasil.total_t))
    print("Rata-rata                 : %s" % format_angka(hasil.rata_t))


def menu_jadwalkan(daftar: Sequence[Pelanggan]) -> None:
    """FR-04: jalankan greedy SPT."""

    if not daftar:
        print("[!] Dataset kosong. Tambahkan pelanggan terlebih dahulu.")
        return

    print("\n=== JADWAL OPTIMAL (SPT) ===")
    print("[i] Asumsi: satu server, semua pelanggan datang pada waktu 0.")
    tampilkan_jadwal(jadwal_spt(daftar))


def menu_bandingkan(daftar: Sequence[Pelanggan]) -> None:
    """FR-06: bandingkan SPT dengan strategi lain."""

    if not daftar:
        print("[!] Dataset kosong. Tambahkan pelanggan terlebih dahulu.")
        return

    hasil = bandingkan_strategi(daftar, batas=BATAS_EXHAUSTIVE)
    rows = [
        [
            strategi.nama,
            ",".join(strategi.urutan),
            format_angka(strategi.total_t),
            format_angka(strategi.rata_t),
            strategi.status,
        ]
        for strategi in hasil
    ]

    print("\n=== PERBANDINGAN STRATEGI ===")
    cetak_tabel(
        ["Strategi", "Urutan", "Total T", "Rata-rata", "Status"],
        rows,
        ["<", "<", ">", ">", "<"],
    )

    if len(daftar) > BATAS_EXHAUSTIVE:
        print(
            "[i] Exhaustive dilewati karena n=%d > %d."
            % (len(daftar), BATAS_EXHAUSTIVE)
        )
    print("[i] OPTIMAL = total T terkecil; SERI = menyamai optimum.")


def menu() -> None:
    """Loop menu utama."""

    daftar = muat_pelanggan()
    if daftar is None:
        print("[!] Perbaiki file data terlebih dahulu, lalu jalankan ulang.")
        return

    while True:
        print("\n=== OptiQueue CLI ===")
        print("1. Lihat pelanggan")
        print("2. Tambah pelanggan")
        print("3. Hapus pelanggan")
        print("4. Jadwalkan (SPT)")
        print("5. Bandingkan strategi")
        print("6. Keluar")

        try:
            pilihan = input("Pilih menu [1-6]: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n[i] Keluar.")
            return

        if pilihan == "1":
            tampilkan_pelanggan(daftar)
        elif pilihan == "2":
            tambah_pelanggan(daftar)
        elif pilihan == "3":
            hapus_pelanggan(daftar)
        elif pilihan == "4":
            menu_jadwalkan(daftar)
        elif pilihan == "5":
            menu_bandingkan(daftar)
        elif pilihan == "6":
            print("[i] Sampai jumpa.")
            return
        else:
            print("[!] Pilihan tidak valid. Masukkan angka 1-6.")


def main() -> None:
    """Titik masuk aplikasi."""

    try:
        menu()
    except (EOFError, KeyboardInterrupt):
        print("\n[i] Program dihentikan.")


if __name__ == "__main__":
    main()
