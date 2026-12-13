"""Unit test untuk logika greedy SPT."""

import unittest

from greedy import (
    Pelanggan,
    bandingkan_strategi,
    jadwal_fifo,
    jadwal_lpt,
    jadwal_spt,
    optimum_exhaustive,
    susun_jadwal,
    validasi_pelanggan,
)


def buat_default():
    return [
        Pelanggan("P1", "Budi", 5.0),
        Pelanggan("P2", "Siti", 10.0),
        Pelanggan("P3", "Andi", 3.0),
    ]


class TestJadwalSPT(unittest.TestCase):
    def test_tc01_contoh_slide(self):
        hasil = jadwal_spt(buat_default())
        self.assertEqual([baris.kode for baris in hasil.baris], ["P3", "P1", "P2"])
        self.assertEqual([baris.selesai for baris in hasil.baris], [3.0, 8.0, 18.0])
        self.assertAlmostEqual(hasil.total_t, 29.0)
        self.assertAlmostEqual(hasil.rata_t, 29.0 / 3.0)

    def test_tc02_satu_pelanggan(self):
        hasil = jadwal_spt([Pelanggan("P1", "Budi", 7.0)])
        self.assertAlmostEqual(hasil.total_t, 7.0)
        self.assertAlmostEqual(hasil.rata_t, 7.0)

    def test_tc03_waktu_seri(self):
        data = [
            Pelanggan("P1", "Budi", 5.0),
            Pelanggan("P2", "Siti", 5.0),
            Pelanggan("P3", "Andi", 2.0),
        ]
        hasil = jadwal_spt(data)
        self.assertEqual([baris.kode for baris in hasil.baris], ["P3", "P1", "P2"])
        self.assertAlmostEqual(hasil.total_t, 21.0)
        self.assertAlmostEqual(hasil.rata_t, 7.0)

    def test_dataset_kosong(self):
        hasil = jadwal_spt([])
        self.assertEqual(hasil.baris, [])
        self.assertEqual(hasil.total_t, 0.0)
        self.assertEqual(hasil.rata_t, 0.0)

    def test_formula_total(self):
        # T = n*t1 + (n-1)*t2 + ... + 1*tn untuk waktu terurut 3, 5, 10.
        hasil = jadwal_spt(buat_default())
        self.assertAlmostEqual(hasil.total_t, 3 * 3 + 2 * 5 + 1 * 10)

    def test_susun_jadwal_prefix(self):
        hasil = susun_jadwal(
            [Pelanggan("P3", "Andi", 3.0), Pelanggan("P1", "Budi", 5.0)]
        )
        self.assertEqual([baris.selesai for baris in hasil.baris], [3.0, 8.0])
        self.assertEqual([baris.mulai for baris in hasil.baris], [0.0, 3.0])
        self.assertEqual([baris.tunggu for baris in hasil.baris], [0.0, 3.0])
        self.assertAlmostEqual(hasil.total_t, 11.0)


class TestStrategiPembanding(unittest.TestCase):
    def test_fifo_dan_lpt(self):
        self.assertAlmostEqual(jadwal_fifo(buat_default()).total_t, 38.0)
        self.assertAlmostEqual(jadwal_lpt(buat_default()).total_t, 43.0)

    def test_exhaustive_optimal(self):
        kode, total = optimum_exhaustive(buat_default())
        self.assertEqual(kode, ["P3", "P1", "P2"])
        self.assertAlmostEqual(total, 29.0)

    def test_exhaustive_dilewati(self):
        data = [Pelanggan("P%d" % i, "N%d" % i, float(i)) for i in range(1, 9)]
        self.assertIsNone(optimum_exhaustive(data, batas=7))

    def test_bandingkan_status_default(self):
        hasil = bandingkan_strategi(buat_default())
        status = {strategi.nama: strategi.status for strategi in hasil}
        self.assertEqual(status["SPT (greedy)"], "OPTIMAL")
        self.assertEqual(status["FIFO"], "-")
        self.assertEqual(status["LPT"], "-")
        self.assertTrue(
            any(
                strategi.nama.startswith("Exhaustive")
                and strategi.status == "OPTIMAL"
                for strategi in hasil
            )
        )

    def test_fifo_seri_ketika_data_terurut(self):
        data = [
            Pelanggan("P1", "Budi", 1.0),
            Pelanggan("P2", "Siti", 2.0),
            Pelanggan("P3", "Andi", 3.0),
        ]
        hasil = bandingkan_strategi(data)
        status = {strategi.nama: strategi.status for strategi in hasil}
        self.assertEqual(status["SPT (greedy)"], "OPTIMAL")
        self.assertEqual(status["FIFO"], "SERI")

    def test_bandingkan_kosong(self):
        self.assertEqual(bandingkan_strategi([]), [])


class TestValidasi(unittest.TestCase):
    def test_input_tidak_valid(self):
        kasus = [
            Pelanggan("", "Budi", 1.0),
            Pelanggan("P1", "", 1.0),
            Pelanggan("P1", "Budi", 0.0),
            Pelanggan("P1", "Budi", -5.0),
            Pelanggan("P1", "Budi", float("nan")),
            Pelanggan("P1", "Budi", float("inf")),
        ]
        for pelanggan in kasus:
            with self.assertRaises(ValueError):
                validasi_pelanggan(pelanggan)

    def test_kode_duplikat(self):
        data = [
            Pelanggan("P1", "Budi", 1.0),
            Pelanggan("p1", "Siti", 2.0),
        ]
        with self.assertRaises(ValueError):
            jadwal_spt(data)


if __name__ == "__main__":
    unittest.main()
