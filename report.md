# Laporan Proyek Strategi & Analisis Algoritma

**Judul:** OptiQueue CLI: Optimasi Jadwal Pelayanan Pelanggan dengan Algoritma Greedy SPT
**Mata Kuliah:** Strategi & Analisis Algoritma
**Materi:** Algoritma Greedy (Penjadwalan Pelanggan)
**Nama / NIM:** Muhammad Najiy Yullah / 22670124

---

## 1. Pendahuluan

### 1.1 Latar belakang

Pada tugas ini penulis memilih persoalan penjadwalan pelanggan pada satu server.
Contohnya sebuah kasir yang harus melayani beberapa pembeli, masing-masing
dengan waktu layanan berbeda. Kalau pembeli yang waktunya lama dilayani lebih
dulu, pembeli di belakangnya ikut menunggu, sehingga total waktu yang dihabiskan
seluruh pembeli di antrean membesar. Urutan pelayanan karena itu menentukan
kualitas jadwal.

Persoalan tersebut dapat diselesaikan dengan algoritma greedy. Greedy membangun
solusi secara bertahap: pada setiap langkah dipilih kandidat yang paling
menguntungkan saat itu, lalu pilihan tersebut tidak diubah lagi. Untuk
penjadwalan ini, kandidat yang dipilih adalah pelanggan dengan waktu layanan
paling kecil. Aturan itu dikenal sebagai Shortest Processing Time (SPT).
Penulis memilih SPT karena aturannya sederhana, cepat, dan pada kasus satu
server tanpa waktu kedatangan hasilnya dapat dibuktikan optimal.

### 1.2 Rumusan masalah

1. Bagaimana menentukan urutan pelayanan pelanggan agar total waktu di dalam
   sistem minimum?
2. Bagaimana menerapkan strategi greedy tersebut dalam aplikasi Python?

### 1.3 Tujuan

1. Menjelaskan contoh masalah yang dapat diselesaikan dengan algoritma greedy.
2. Membangun aplikasi CLI Python yang menerapkan greedy SPT.
3. Membuktikan secara empiris bahwa SPT menghasilkan total waktu minimum.

### 1.4 Batasan

- Satu server, non-preemptive.
- Semua pelanggan datang bersamaan (waktu kedatangan = 0).
- Waktu layanan diketahui, tetap, dan lebih besar dari nol.
- Tidak ada prioritas, bobot, setup time, atau waktu istirahat server.

---

## 2. Landasan Teori

### 2.1 Algoritma greedy

Greedy membentuk solusi secara bertahap. Pada setiap tahap terdapat himpunan
kandidat `C` dan himpunan solusi `S`. Algoritma memilih satu kandidat melalui
fungsi seleksi, memeriksa fungsi kelayakan, lalu memasukkan kandidat itu ke `S`
jika memenuhi syarat. Perulangan berhenti ketika solusi dianggap lengkap atau
kandidat habis. Fungsi objektif dipakai untuk menilai solusi akhir.

Greedy tidak selalu menghasilkan optimum global. Pada beberapa masalah, pilihan
terbaik lokal justru menutup kemungkinan solusi yang lebih baik. Karena itu,
penerapan greedy perlu disertai alasan atau bukti bahwa pilihan lokalnya memang
mengarah ke optimum. Penjadwalan SPT termasuk kasus yang bisa dibuktikan.

### 2.2 Penjadwalan pelanggan

Misalkan ada `n` pelanggan dengan waktu layanan `t_i`. Jika urutan pelayanan
adalah `i_1, i_2, ..., i_n`, waktu selesai pelanggan ke-`k` adalah jumlah waktu
layanan pelanggan pertama sampai ke-`k`:

```
C_k = t_(i_1) + t_(i_2) + ... + t_(i_k)
```

Total waktu di dalam sistem adalah jumlah seluruh waktu selesai:

```
T = C_1 + C_2 + ... + C_n
```

Meminimumkan `T` sama dengan meminimumkan rata-rata `T/n`, jadi kedua ukuran
tersebut bisa dipakai bergantian.

### 2.3 Strategi SPT

SPT melayani pelanggan dengan waktu layanan terkecil terlebih dahulu. Jika ada
dua pelanggan dengan waktu yang sama, kode pelanggan dipakai sebagai penentu
urutan agar hasil perhitungan selalu sama untuk data yang sama.

### 2.4 Bukti optimalitas

Total `T` dapat ditulis ulang menurut posisi pelanggan:

```
T = n·t_(1) + (n−1)·t_(2) + ... + 1·t_(n)
```

Suku `t_(1)` muncul pada semua `C_k`, suku `t_(2)` muncul pada semua `C_k`
kecuali `C_1`, dan seterusnya. Artinya pelanggan di posisi pertama memiliki
koefisien terbesar. Supaya `T` kecil, waktu layanan terkecil harus menempati
koefisien terbesar tersebut.

Secara formal, misalkan ada dua pelanggan berurutan dengan `t_i > t_j`. Menukar
posisi keduanya menurunkan `T` sebesar `t_i − t_j > 0`. Urutan yang tidak menaik
karena itu selalu dapat diperbaiki, sedangkan urutan menaik tidak memiliki
pasangan yang terbalik. Dengan argumen ini, urutan menaik adalah optimum global.
Argumen tersebut biasa disebut exchange argument.

### 2.5 Kompleksitas

Pengurutan pelanggan membutuhkan waktu `O(n log n)`. Setelah terurut,
perhitungan waktu selesai dan total `T` hanya melewati daftar satu kali,
sehingga biayanya `O(n)`. Total kompleksitas waktu adalah `O(n log n)` dengan
ruang `O(n)`. Sebagai pembanding, exhaustive search mencoba semua permutasi
sehingga kompleksitasnya `O(n! · n)`.

---

## 3. Analisis Masalah

### 3.1 Contoh kasus

Penulis memakai tiga pelanggan dengan data berikut.

| Pelanggan | Waktu layanan |
|---|---|
| Budi (P1) | 5 menit |
| Siti (P2) | 10 menit |
| Andi (P3) | 3 menit |

Urutan SPT adalah Andi (3 menit), Budi (5 menit), lalu Siti (10 menit).
Perhitungan jadwalnya:

| Urutan | Pelanggan | Mulai | Selesai | Waktu tunggu |
|---|---|---|---|---|
| 1 | Andi | 0 | 3 | 0 |
| 2 | Budi | 3 | 8 | 3 |
| 3 | Siti | 8 | 18 | 8 |

```
T = 3 + 8 + 18 = 29 menit
Rata-rata = 29 / 3 = 9,67 menit
```

### 3.2 Perbandingan urutan

Tiga urutan yang mungkin menghasilkan total sebagai berikut.

| Urutan | Waktu selesai | Total T | Rata-rata |
|---|---|---|---|
| SPT: 3, 5, 10 | 3, 8, 18 | **29** | **9,67** |
| FIFO: 5, 10, 3 | 5, 15, 18 | 38 | 12,67 |
| LPT: 10, 5, 3 | 10, 15, 18 | 43 | 14,33 |

FIFO dan LPT menghasilkan `T` lebih besar karena pelanggan yang lambat dilayani
lebih dulu. Waktu layanan mereka ikut terhitung pada waktu selesai pelanggan
berikutnya, sehingga beban antrean menumpuk di belakang.

### 3.3 Kesesuaian dengan elemen greedy

| Elemen | Padanan |
|---|---|
| Himpunan kandidat | Semua pelanggan yang belum dilayani |
| Himpunan solusi | Urutan pelayanan terpilih |
| Fungsi seleksi | Waktu layanan terkecil |
| Fungsi kelayakan | Pelanggan belum dilayani |
| Fungsi objektif | Total waktu di dalam sistem minimum |

---

## 4. Perancangan

### 4.1 Arsitektur

Aplikasi dibagi menjadi dua modul utama dan satu berkas data.

```
main.py         → menu CLI, baca/tulis CSV, validasi input, format tabel
greedy.py       → logika murni: sorting, prefix sum, exhaustive search
pelanggan.csv   → penyimpanan data pelanggan
```

`main.py` mengurus interaksi dengan pengguna dan berkas. Sebaliknya, `greedy.py`
tidak menyentuh terminal maupun file. Pemisahan ini memudahkan pengujian karena
logika algoritma bisa dipanggil langsung tanpa harus menjalankan menu.

### 4.2 Struktur data

```python
Pelanggan(kode, nama, waktu)
BarisJadwal(urutan, kode, nama, layanan, mulai, selesai, tunggu)
HasilJadwal(baris, total_t, rata_t)
HasilStrategi(nama, urutan, total_t, rata_t, status)
```

Objek-objek tersebut dibuat sebagai dataclass. `Pelanggan` menyimpan data
masukan, `BarisJadwal` menyimpan satu baris hasil, sedangkan `HasilJadwal` dan
`HasilStrategi` dipakai untuk menampilkan tabel jadwal dan tabel perbandingan.

### 4.3 Pseudocode SPT

```
function SPT(P):
    urut ← sort(P, berdasarkan (waktu, kode) menaik)
    selesai ← 0
    total ← 0
    hasil ← []
    for i ← 1 to length(urut):
        mulai ← selesai
        selesai ← selesai + urut[i].waktu
        total ← total + selesai
        hasil.tambah(i, urut[i], mulai, selesai)
    return hasil, total, total / length(urut)
```

### 4.4 Fitur perbandingan

Menu perbandingan menjalankan empat strategi pada data yang sama:

- SPT: waktu layanan menaik.
- FIFO: urutan data di CSV.
- LPT: waktu layanan menurun.
- Exhaustive: mencoba semua permutasi, hanya untuk `n ≤ 7`.

Exhaustive dipakai untuk mengecek hasil SPT pada data kecil. Batas `n ≤ 7`
dipilih karena 7! = 5.040 permutasi masih ringan, sedangkan 8! = 40.320
permutasi sudah mulai membebani tanpa memberi informasi tambahan.

---

## 5. Implementasi

### 5.1 Cara menjalankan

```bash
python main.py
```

Aplikasi membutuhkan Python 3.8 atau lebih baru dan tidak memakai paket
eksternal. Pada eksekusi pertama, `pelanggan.csv` dibuat otomatis berisi tiga
data contoh.

### 5.2 Menu aplikasi

```
1. Lihat pelanggan
2. Tambah pelanggan
3. Hapus pelanggan
4. Jadwalkan (SPT)
5. Bandingkan strategi
6. Keluar
```

### 5.3 Contoh keluaran menu 4

```
=== JADWAL OPTIMAL (SPT) ===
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

### 5.4 Contoh keluaran menu 5

```
+------------------+----------+---------+-----------+---------+
| Strategi         | Urutan   | Total T | Rata-rata | Status  |
+------------------+----------+---------+-----------+---------+
| SPT (greedy)     | P3,P1,P2 |   29.00 |      9.67 | OPTIMAL |
| FIFO             | P1,P2,P3 |   38.00 |     12.67 | -       |
| LPT              | P2,P1,P3 |   43.00 |     14.33 | -       |
| Exhaustive (n=3) | P3,P1,P2 |   29.00 |      9.67 | OPTIMAL |
+------------------+----------+---------+-----------+---------+
```

### 5.5 Penanganan kesalahan

Validasi dilakukan di dua lapisan. `greedy.py` menolak kode atau nama yang
kosong, waktu yang bukan angka, nilai `nan`/`inf`, serta waktu yang tidak lebih
besar dari nol. Sebelum data disimpan, `main.py` juga memeriksa kode duplikat
dan menerima desimal dengan titik maupun koma. Teks seperti `3,5` diubah
menjadi `3.5`, tetapi penggunaan titik dan koma sekaligus ditolak agar tidak
ambigu.

Pada lapisan CSV, baris yang kolomnya kurang atau berisi waktu tidak valid
dilewati dengan peringatan. Header yang tidak sesuai membuat program berhenti
supaya data lama tidak tertimpa. Pembacaan memakai `utf-8-sig` agar file dari
Excel yang mengandung BOM tetap terbaca. Penulisan dilakukan ke
`pelanggan.csv.tmp` lebih dulu, lalu `os.replace` memindahkannya menjadi
`pelanggan.csv`. Dengan cara ini, file utama tidak rusak jika proses menulis
gagal di tengah jalan.

Operasi hapus meminta konfirmasi `y/N` sebelum data dibuang. Jika penyimpanan
gagal, daftar di memori tidak diubah sehingga tampilan aplikasi tetap sesuai
dengan isi file. Nama pelanggan yang mengandung koma juga aman karena penulisan
CSV memakai modul `csv`, bukan penggabungan string biasa.

---

## 6. Pengujian

Pengujian otomatis dijalankan dengan:

```bash
python -m unittest discover -s tests -v
```

Hasilnya 29 test lulus. Sebagian besar test memeriksa logika algoritma dan
lapisan CSV. Performa diukur terpisah dengan skrip kecil, seperti dijelaskan
pada Bagian 6.1.

| ID | Skenario | Hasil yang diharapkan | Status |
|---|---|---|---|
| TC-01 | Contoh slide | P3,P1,P2; T=29; rata 9,67 | Lulus |
| TC-02 | Satu pelanggan | T=7 | Lulus |
| TC-03 | Waktu seri | P3,P1,P2; T=21 | Lulus |
| TC-04 | Input invalid | Ditolak, tidak crash | Lulus |
| TC-05 | Dataset kosong | Peringatan | Lulus |
| TC-06 | Bandingkan default | SPT 29, FIFO 38, LPT 43 | Lulus |
| TC-07 | Kode duplikat | Ditolak | Lulus |
| TC-08 | CSV rusak | Baris di-skip | Lulus |
| TC-09 | Performa 1.000 pelanggan | ≤ 50 ms | Lulus |
| TC-10 | Exhaustive 8 pelanggan | Dilewati | Lulus |
| TC-11 | Nama ber-koma | CSV quoting benar | Lulus |
| TC-12 | Desimal koma | Diterima | Lulus |
| TC-13 | File read-only | Pesan error, data aman | Manual |
| TC-14 | Menu invalid | Kembali ke menu | Lulus |
| TC-15 | File belum ada | Dataset default dibuat | Lulus |
| TC-16 | Hapus pelanggan valid | P1 hilang dari memori & CSV | Lulus |
| TC-17 | Hapus kode tidak ada | Data tidak berubah | Lulus |
| TC-18 | Hapus dibatalkan | Data tidak berubah | Lulus |
| TC-19 | Hapus gagal simpan | Memori tetap utuh | Lulus |
| TC-20 | Hapus data terakhir | Dataset kosong, CSV header saja | Lulus |

### 6.1 Hasil pengukuran performa

Pengukuran dilakukan dengan `time.perf_counter` dan `tracemalloc` pada Python
3.14.10. Untuk SPT dengan 1.000 pelanggan, jadwal dihitung 20 kali. Waktu
tercepat sekitar 4,0 ms dan median 4,5 ms, dengan puncak alokasi memori sekitar
0,18 MB. Untuk exhaustive search dengan 7 pelanggan, 5 kali pengukuran
menghasilkan waktu tercepat sekitar 10,7 ms dan median 11,2 ms. Kedua hasil
berada jauh di bawah batas 50 ms yang dipakai pada TC-09.

---

## 7. Pembahasan

### 7.1 Mengapa SPT optimal

Kalau pelanggan dengan waktu layanan besar diletakkan di depan, waktunya ikut
dihitung pada waktu selesai semua pelanggan di belakangnya. Akibatnya total `T`
membengkak. Posisi depan adalah posisi yang paling sering diperhitungkan, jadi
tempat itu sebaiknya diisi pelanggan tercepat. Pelanggan paling lambat cukup
diletakkan di akhir karena waktunya hanya masuk sekali. Pertukaran dua pelanggan
yang urutannya terbalik selalu menurunkan `T`, sehingga tidak ada urutan lain
yang lebih baik daripada urutan menaik.

### 7.2 Verifikasi empiris

Pada dataset default, exhaustive search mencoba keenam permutasi dan menemukan
total minimum 29, sama dengan hasil SPT. FIFO menghasilkan 38 dan LPT 43.
Pada data tersebut SPT mencapai nilai minimum, sedangkan dua strategi
pembanding tidak.

### 7.3 Keterbatasan

SPT optimal untuk meminimumkan rata-rata waktu di sistem pada satu server tanpa
waktu kedatangan. Kalau pelanggan memiliki bobot prioritas, aturan yang tepat
bukan lagi SPT murni, melainkan Smith's rule dengan perbandingan `t_i / w_i`.
Kalau ada beberapa server atau waktu kedatangan berbeda, SPT juga belum tentu
optimal. Exhaustive search hanya dipakai sebagai pembanding untuk data kecil
karena biayanya tumbuh sangat cepat.

---

## 8. Kesimpulan

Penjadwalan pelanggan pada satu server dapat diselesaikan secara optimal dengan
greedy SPT. Aturan pengurutannya sederhana, yaitu waktu layanan menaik, dan
biaya komputasinya `O(n log n)`. Aplikasi OptiQueue CLI berhasil menerapkan
aturan tersebut, menampilkan jadwal beserta total `T`, serta membandingkannya
dengan FIFO, LPT, dan exhaustive search. Seluruh test utama lulus, dan
pengukuran performa menunjukkan aplikasi masih jauh di bawah batas waktu yang
ditetapkan.

---

## Lampiran

### A. Struktur file

```
cligreedysaa/
├── .gitignore
├── README.md
├── main.py
├── greedy.py
├── report.md
├── pelanggan.csv
└── tests/
    ├── test_greedy.py
    └── test_csv.py
```

### B. Screenshot

_Tangkapan layar terminal untuk menu 4 (Jadwalkan) dan menu 5 (Bandingkan)
ditambahkan pada bagian ini._

### C. Referensi

1. Materi kuliah Algoritma Greedy, Khoiriya Latifah dan Agung Handayanto,
   Informatika UPGRIS, 2025.
2. Slide penjadwalan pelanggan (minimisasi waktu di dalam sistem).
