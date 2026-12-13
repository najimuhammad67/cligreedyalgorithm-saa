"""Unit test untuk lapisan CSV dan penambahan pelanggan."""

import contextlib
import io
import os
import tempfile
import unittest
from unittest import mock

import main
from greedy import Pelanggan


class TestCSV(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "pelanggan.csv")
        self.path_lama = main.CSV_PATH
        main.CSV_PATH = self.path

    def tearDown(self):
        main.CSV_PATH = self.path_lama
        self.tmp.cleanup()

    def _muat(self):
        with contextlib.redirect_stdout(io.StringIO()):
            return main.muat_pelanggan()

    def _simpan(self, daftar):
        with contextlib.redirect_stdout(io.StringIO()):
            return main.simpan_pelanggan(daftar)

    def test_fr01_auto_init(self):
        self.assertFalse(os.path.exists(self.path))
        data = self._muat()
        self.assertTrue(os.path.exists(self.path))
        self.assertEqual([p.kode for p in data], ["P1", "P2", "P3"])
        self.assertEqual([p.waktu for p in data], [5.0, 10.0, 3.0])

    def test_roundtrip_nama_ber_koma(self):
        data = [Pelanggan("P1", "Budi, S.Pd", 5.0)]
        self.assertTrue(self._simpan(data))
        hasil = self._muat()
        self.assertEqual(len(hasil), 1)
        self.assertEqual(hasil[0].nama, "Budi, S.Pd")

    def test_skip_baris_rusak(self):
        with open(self.path, "w", encoding="utf-8", newline="") as berkas:
            berkas.write(
                "kode,nama,waktu_layanan\n"
                "P1,Budi,5.0\n"
                "P2,Siti\n"
                "P3,Andi,abc\n"
                "P4,Rina,3.0\n"
            )
        data = self._muat()
        self.assertEqual([p.kode for p in data], ["P1", "P4"])

    def test_header_salah(self):
        with open(self.path, "w", encoding="utf-8", newline="") as berkas:
            berkas.write("id,nama,waktu\nP1,Budi,5\n")
        self.assertIsNone(self._muat())

    def test_file_kosong(self):
        with open(self.path, "w", encoding="utf-8"):
            pass
        self.assertEqual(self._muat(), [])

    def test_bom_utf8(self):
        with open(self.path, "w", encoding="utf-8-sig", newline="") as berkas:
            berkas.write("kode,nama,waktu_layanan\nP1,Budi,5.0\n")
        data = self._muat()
        self.assertEqual([p.kode for p in data], ["P1"])

    def test_tambah_duplikat_ditolak(self):
        data = [Pelanggan("P1", "Budi", 5.0)]
        self.assertTrue(self._simpan(data))
        with mock.patch("builtins.input", side_effect=["p1"]):
            with contextlib.redirect_stdout(io.StringIO()):
                main.tambah_pelanggan(data)
        self.assertEqual(len(data), 1)

    def test_tambah_valid_desima_koma(self):
        data = []
        with mock.patch("builtins.input", side_effect=["P1", "Budi", "5,5"]):
            with contextlib.redirect_stdout(io.StringIO()):
                main.tambah_pelanggan(data)
        self.assertEqual(len(data), 1)
        self.assertAlmostEqual(data[0].waktu, 5.5)
        with open(self.path, "r", encoding="utf-8") as berkas:
            isi = berkas.read()
        self.assertIn("P1", isi)
        self.assertIn("5.50", isi)

    def test_tambah_waktu_invalid(self):
        data = []
        with mock.patch("builtins.input", side_effect=["P1", "Budi", "-5"]):
            with contextlib.redirect_stdout(io.StringIO()):
                main.tambah_pelanggan(data)
        self.assertEqual(data, [])

    def test_hapus_pelanggan_valid(self):
        data = [Pelanggan("P1", "Budi", 5.0), Pelanggan("P2", "Siti", 10.0)]
        self.assertTrue(self._simpan(data))
        with mock.patch("builtins.input", side_effect=["p1", "y"]):
            with contextlib.redirect_stdout(io.StringIO()):
                main.hapus_pelanggan(data)
        self.assertEqual([p.kode for p in data], ["P2"])
        hasil = self._muat()
        self.assertEqual([p.kode for p in hasil], ["P2"])
        self.assertFalse(os.path.exists(self.path + ".tmp"))

    def test_hapus_kode_tidak_ditemukan(self):
        data = [Pelanggan("P1", "Budi", 5.0)]
        self.assertTrue(self._simpan(data))
        with mock.patch("builtins.input", side_effect=["P9"]):
            with contextlib.redirect_stdout(io.StringIO()):
                main.hapus_pelanggan(data)
        self.assertEqual([p.kode for p in data], ["P1"])
        self.assertEqual([p.kode for p in self._muat()], ["P1"])

    def test_hapus_dibatalkan(self):
        data = [Pelanggan("P1", "Budi", 5.0)]
        self.assertTrue(self._simpan(data))
        with mock.patch("builtins.input", side_effect=["P1", "n"]):
            with contextlib.redirect_stdout(io.StringIO()):
                main.hapus_pelanggan(data)
        self.assertEqual([p.kode for p in data], ["P1"])
        self.assertEqual([p.kode for p in self._muat()], ["P1"])

    def test_hapus_simpan_gagal_tidak_mengubah_memori(self):
        data = [Pelanggan("P1", "Budi", 5.0)]
        with mock.patch("builtins.input", side_effect=["P1", "y"]):
            with mock.patch.object(main, "simpan_pelanggan", return_value=False):
                with contextlib.redirect_stdout(io.StringIO()):
                    main.hapus_pelanggan(data)
        self.assertEqual([p.kode for p in data], ["P1"])

    def test_hapus_data_terakhir(self):
        data = [Pelanggan("P1", "Budi", 5.0)]
        self.assertTrue(self._simpan(data))
        with mock.patch("builtins.input", side_effect=["P1", "ya"]):
            with contextlib.redirect_stdout(io.StringIO()):
                main.hapus_pelanggan(data)
        self.assertEqual(data, [])
        self.assertEqual(self._muat(), [])
        with open(self.path, "r", encoding="utf-8") as berkas:
            self.assertEqual(berkas.read().strip(), "kode,nama,waktu_layanan")

    def test_simpan_atomic_tanpa_tmp(self):
        self.assertTrue(self._simpan([Pelanggan("P1", "Budi", 5.0)]))
        self.assertFalse(os.path.exists(self.path + ".tmp"))


if __name__ == "__main__":
    unittest.main()
