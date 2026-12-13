# OptiQueue CLI

Aplikasi terminal sederhana untuk **menjadwalkan pelanggan pada satu server**
agar total waktu di dalam sistem minimum. Dibuat untuk tugas
**Strategi & Analisis Algoritma** dengan materi **Algoritma Greedy**.

## Masalah

Satu server (kasir, pompa, mesin, dan sebagainya) melayani beberapa pelanggan.
Setiap pelanggan punya waktu layanan berbeda. Urutan pelayanan menentukan
total waktu yang dihabiskan semua pelanggan di dalam sistem:

```
T = C1 + C2 + ... + Cn
```

dengan `Ci` adalah waktu selesai pelanggan ke-i. Semua pelanggan diasumsikan
datang pada waktu 0.

## Strategi greedy

**SPT (Shortest Processing Time):** layani pelanggan dengan waktu layanan
paling kecil terlebih dahulu.

Contoh: waktu layanan `5, 10, 3` → urutan `3, 5, 10`.

```
Andi selesai 3, Budi selesai 8, Siti selesai 18
T = 3 + 8 + 18 = 29
```

SPT selalu optimal untuk kasus ini (bukti: exchange argument — menukar dua
pelanggan yang "terbalik" selalu menurunkan total `T`).

Kompleksitas: **O(n log n)** karena pengurutan, ruang **O(n)**.

## Fitur

- Membaca dan menyimpan data pelanggan di `pelanggan.csv`.
- Membuat dataset default otomatis saat file belum ada.
- Menampilkan daftar pelanggan.
- Menambah pelanggan dengan validasi.
- Menghapus pelanggan berdasarkan kode dengan konfirmasi.
- Menghitung jadwal optimal dengan greedy SPT.
- Membandingkan SPT dengan FIFO, LPT, dan exhaustive search (n ≤ 7).

## Cara menjalankan

Prasyarat: Python 3.8 atau lebih baru. Tidak perlu `pip install`.

```bash
python main.py
```

Pada eksekusi pertama, file `pelanggan.csv` dibuat otomatis berisi:

| Kode | Nama | Waktu layanan |
|---|---|---|
| P1 | Budi | 5.0 |
| P2 | Siti | 10.0 |
| P3 | Andi | 3.0 |

Menu:

```
1. Lihat pelanggan
2. Tambah pelanggan
3. Hapus pelanggan
4. Jadwalkan (SPT)
5. Bandingkan strategi
6. Keluar
```

## Contoh output

Menu **3 (Hapus):**

```
Kode pelanggan yang dihapus: p2
[i] Data yang akan dihapus:
+------+------+---------------+
| Kode | Nama | Waktu (menit) |
+------+------+---------------+
| P2   | Siti |         10.00 |
+------+------+---------------+
Hapus P2 (Siti)? [y/N]: y
[-] Pelanggan P2 (Siti) dihapus.
```

Konfirmasi hanya dilanjutkan jika dijawab `y` atau `ya`; jawaban lain
membatalkan penghapusan tanpa mengubah data.

Menu **4 (Jadwalkan):**

```
=== JADWAL OPTIMAL (SPT) ===
[i] Asumsi: satu server, semua pelanggan datang pada waktu 0.
+--------+------+------+---------+-------+---------+--------+
| Urutan | Kode | Nama | Layanan | Mulai | Selesai | Tunggu |
+--------+------+------+---------+-------+---------+--------+
| 1      | P3   | Andi |    3.00 |  0.00 |    3.00 |   0.00 |
| 2      | P1   | Budi |    5.00 |  3.00 |    8.00 |   3.00 |
| 3      | P2   | Siti |   10.00 |  8.00 |   18.00 |   8.00 |
+--------+------+------+---------+-------+---------+--------+
Total waktu di sistem (T) : 29.00
Rata-rata                 : 9.67
```

Menu **5 (Bandingkan):**

```
=== PERBANDINGAN STRATEGI ===
+------------------+-----------+---------+-----------+---------+
| Strategi         | Urutan    | Total T | Rata-rata | Status  |
+------------------+-----------+---------+-----------+---------+
| SPT (greedy)     | P3,P1,P2  |   29.00 |      9.67 | OPTIMAL |
| FIFO             | P1,P2,P3  |   38.00 |     12.67 | -       |
| LPT              | P2,P1,P3  |   43.00 |     14.33 | -       |
| Exhaustive (n=3) | P3,P1,P2  |   29.00 |      9.67 | OPTIMAL |
+------------------+-----------+---------+-----------+---------+
```

## Format data

`pelanggan.csv`:

```csv
kode,nama,waktu_layanan
P1,Budi,5.00
P2,Siti,10.00
P3,Andi,3.00
```

Aturan:

- `kode` unik (tidak peka huruf besar/kecil), disimpan dalam huruf besar.
- `waktu_layanan` harus > 0 dan berupa angka finite.
- CSV memakai titik desimal. Input terminal boleh memakai titik atau koma.
- Nama yang mengandung koma akan di-quote otomatis oleh modul `csv`.
- Baris tidak valid akan dilewati dengan peringatan.

## Struktur proyek

```
cligreedysaa/
├── main.py            # menu CLI + baca/tulis CSV
├── greedy.py          # logika algoritma (tanpa I/O)
├── pelanggan.csv      # dibuat otomatis
├── tests/
│   ├── test_greedy.py
│   └── test_csv.py
├── prd.md             # kebutuhan produk versi penjadwalan
├── prd-fractional.md  # arsip PRD lama (fractional knapsack)
├── laporan.md         # laporan proyek
└── README.md
```

## Menjalankan pengujian

```bash
python -m unittest discover -s tests -v
```

## Asumsi & keterbatasan

- Satu server, non-preemptive.
- Semua pelanggan datang bersamaan (arrival time = 0).
- Tidak ada prioritas, bobot, setup time, atau waktu istirahat server.
- SPT optimal untuk meminimumkan rata-rata waktu di sistem pada asumsi di atas.
  Jika ada bobot prioritas, aturannya berubah (Smith's rule); jika ada banyak
  server atau arrival time, SPT belum tentu optimal.
- Exhaustive search hanya untuk n ≤ 7 agar tetap cepat.
