"""Logika murni algoritma greedy SPT (Shortest Processing Time).

Modul ini tidak melakukan I/O terminal maupun file. Semua fungsi menerima
daftar Pelanggan dan mengembalikan hasil perhitungan sehingga mudah diuji.

Asumsi masalah (sesuai materi penjadwalan pelanggan):
- satu server, non-preemptive;
- semua pelanggan tersedia sejak waktu 0;
- waktu layanan t_i > 0 dan diketahui.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from itertools import permutations
from typing import List, Optional, Sequence, Tuple


@dataclass(frozen=True)
class Pelanggan:
    """Satu pelanggan yang akan dilayani server."""

    kode: str
    nama: str
    waktu: float


@dataclass(frozen=True)
class BarisJadwal:
    """Satu baris hasil penjadwalan."""

    urutan: int
    kode: str
    nama: str
    layanan: float
    mulai: float
    selesai: float
    tunggu: float


@dataclass(frozen=True)
class HasilJadwal:
    """Hasil lengkap satu strategi penjadwalan."""

    baris: List[BarisJadwal]
    total_t: float
    rata_t: float


@dataclass(frozen=True)
class HasilStrategi:
    """Ringkasan satu strategi untuk tabel perbandingan."""

    nama: str
    urutan: List[str]
    total_t: float
    rata_t: float
    status: str  # "OPTIMAL" | "SERI" | "-"


TOLERANSI = 1e-9


def _kunci_kode(pelanggan: Pelanggan) -> str:
    """Kunci pembanding kode: tanpa spasi tepi dan tidak peka huruf besar/kecil."""

    return pelanggan.kode.strip().upper()


def validasi_pelanggan(pelanggan: Pelanggan) -> None:
    """Pastikan satu pelanggan valid.

    Raises:
        ValueError: jika kode/nama kosong, waktu bukan angka finite, atau
            waktu <= 0.
    """

    if not pelanggan.kode or not pelanggan.kode.strip():
        raise ValueError("Kode pelanggan tidak boleh kosong.")
    if not pelanggan.nama or not pelanggan.nama.strip():
        raise ValueError("Nama pelanggan tidak boleh kosong.")
    if not isinstance(pelanggan.waktu, (int, float)):
        raise ValueError("Waktu layanan harus berupa angka.")
    if not math.isfinite(float(pelanggan.waktu)):
        raise ValueError("Waktu layanan harus berupa angka finite.")
    if pelanggan.waktu <= 0:
        raise ValueError("Waktu layanan harus lebih besar dari 0.")


def _validasi_daftar(daftar: Sequence[Pelanggan]) -> None:
    """Validasi seluruh daftar, termasuk duplikat kode."""

    terlihat = set()
    for pelanggan in daftar:
        validasi_pelanggan(pelanggan)
        kode = _kunci_kode(pelanggan)
        if kode in terlihat:
            raise ValueError("Kode pelanggan duplikat: %s" % kode)
        terlihat.add(kode)


def susun_jadwal(urutan: Sequence[Pelanggan]) -> HasilJadwal:
    """Hitung jadwal untuk urutan pelanggan yang sudah ditentukan.

    Total waktu di dalam sistem T adalah jumlah waktu selesai semua
    pelanggan (prefix sum waktu layanan).
    """

    _validasi_daftar(urutan)

    selesai = 0.0
    total_t = 0.0
    baris: List[BarisJadwal] = []

    for nomor, pelanggan in enumerate(urutan, start=1):
        mulai = selesai
        selesai += pelanggan.waktu
        total_t += selesai
        baris.append(
            BarisJadwal(
                urutan=nomor,
                kode=pelanggan.kode,
                nama=pelanggan.nama,
                layanan=pelanggan.waktu,
                mulai=mulai,
                selesai=selesai,
                tunggu=mulai,
            )
        )

    rata_t = total_t / len(urutan) if urutan else 0.0
    return HasilJadwal(baris=baris, total_t=total_t, rata_t=rata_t)


def jadwal_spt(pelanggan: Sequence[Pelanggan]) -> HasilJadwal:
    """Greedy SPT: layani pelanggan dengan waktu layanan terkecil dulu.

    Tie-break memakai kode pelanggan agar hasil deterministik.
    """

    urutan = sorted(pelanggan, key=lambda p: (p.waktu, _kunci_kode(p)))
    return susun_jadwal(urutan)


def jadwal_lpt(pelanggan: Sequence[Pelanggan]) -> HasilJadwal:
    """Strategi pembanding: waktu layanan terbesar dulu (Longest Processing Time)."""

    urutan = sorted(pelanggan, key=lambda p: (-p.waktu, _kunci_kode(p)))
    return susun_jadwal(urutan)


def jadwal_fifo(pelanggan: Sequence[Pelanggan]) -> HasilJadwal:
    """Strategi pembanding: layani sesuai urutan data (First In First Out)."""

    return susun_jadwal(list(pelanggan))


def total_dari_urutan(urutan: Sequence[Pelanggan]) -> float:
    """Hitung total T saja tanpa membentuk objek hasil (untuk exhaustive)."""

    selesai = 0.0
    total_t = 0.0
    for pelanggan in urutan:
        selesai += pelanggan.waktu
        total_t += selesai
    return total_t


def optimum_exhaustive(
    pelanggan: Sequence[Pelanggan], batas: int = 7
) -> Optional[Tuple[List[str], float]]:
    """Cari urutan dengan T minimum dengan mencoba semua permutasi.

    Args:
        pelanggan: daftar pelanggan.
        batas: jumlah pelanggan maksimum yang masih dicoba (default 7).

    Returns:
        (daftar kode urutan optimal, total T) atau None jika jumlah pelanggan
        melebihi batas.

    Tie-break: jika ada beberapa urutan dengan T sama, pilih urutan yang
    kodenya paling kecil secara leksikografis agar deterministik.
    """

    daftar = list(pelanggan)
    if not daftar:
        return ([], 0.0)
    if len(daftar) > batas:
        return None

    _validasi_daftar(daftar)

    terbaik_t: Optional[float] = None
    terbaik_kode: Optional[Tuple[str, ...]] = None

    for permutasi in permutations(daftar):
        total = total_dari_urutan(permutasi)
        kode = tuple(p.kode for p in permutasi)
        if (
            terbaik_t is None
            or total < terbaik_t - TOLERANSI
            or (abs(total - terbaik_t) <= TOLERANSI and kode < terbaik_kode)
        ):
            terbaik_t = total
            terbaik_kode = kode

    # Secara logika selalu terisi karena daftar tidak kosong.
    assert terbaik_t is not None and terbaik_kode is not None
    return (list(terbaik_kode), terbaik_t)


def _status_strategi(nama: str, total: float, acuan: float) -> str:
    """Tentukan status sebuah strategi terhadap total T acuan."""

    if abs(total - acuan) > TOLERANSI:
        return "-"
    if nama.startswith("SPT") or nama.startswith("Exhaustive"):
        return "OPTIMAL"
    return "SERI"


def bandingkan_strategi(
    pelanggan: Sequence[Pelanggan], batas: int = 7
) -> List[HasilStrategi]:
    """Jalankan SPT, FIFO, LPT, dan exhaustive search untuk perbandingan.

    Jika jumlah pelanggan melebihi batas, exhaustive dilewati dan SPT dipakai
    sebagai acuan optimal (sesuai teorema SPT).
    """

    daftar = list(pelanggan)
    if not daftar:
        return []

    _validasi_daftar(daftar)

    hasil_spt = jadwal_spt(daftar)
    hasil_fifo = jadwal_fifo(daftar)
    hasil_lpt = jadwal_lpt(daftar)
    optimum = optimum_exhaustive(daftar, batas)

    acuan = optimum[1] if optimum is not None else hasil_spt.total_t
    hasil: List[HasilStrategi] = []

    for nama, jadwal in (
        ("SPT (greedy)", hasil_spt),
        ("FIFO", hasil_fifo),
        ("LPT", hasil_lpt),
    ):
        hasil.append(
            HasilStrategi(
                nama=nama,
                urutan=[baris.kode for baris in jadwal.baris],
                total_t=jadwal.total_t,
                rata_t=jadwal.rata_t,
                status=_status_strategi(nama, jadwal.total_t, acuan),
            )
        )

    if optimum is not None:
        kode_optimum, total_optimum = optimum
        hasil.append(
            HasilStrategi(
                nama="Exhaustive (n=%d)" % len(daftar),
                urutan=kode_optimum,
                total_t=total_optimum,
                rata_t=total_optimum / len(daftar),
                status="OPTIMAL",
            )
        )

    return hasil
