from datetime import date, datetime, timedelta
from django.test import TestCase

from dompetku.domain.enums import JenisAkun, JenisKategori
from dompetku.domain.pengguna import Pengguna
from dompetku.domain.kategori import Kategori
from dompetku.domain.akun import Akun
from dompetku.domain.transaksi import Pemasukan, Pengeluaran
from dompetku.domain.anggaran import Anggaran
from dompetku.domain.laporan import Laporan
from dompetku.domain.manager import PengelolaKeuangan

class DomainOOPTests(TestCase):
    def test_pengguna_encapsulation_dan_penguncian(self):
        """Uji encapsulation PIN dan penguncian setelah 3 kali gagal berturut-turut."""
        pengguna = Pengguna(nama="Andi", pin="1234")
        self.assertEqual(pengguna.nama, "Andi")
        self.assertFalse(pengguna.is_terkunci())

        # PIN benar
        self.assertTrue(pengguna.verifikasi_pin("1234"))
        self.assertEqual(pengguna.percobaan_gagal, 0)

        # 1x salah
        self.assertFalse(pengguna.verifikasi_pin("0000"))
        self.assertEqual(pengguna.percobaan_gagal, 1)

        # 2x salah
        self.assertFalse(pengguna.verifikasi_pin("1111"))
        self.assertEqual(pengguna.percobaan_gagal, 2)

        # 3x salah -> terkunci
        self.assertFalse(pengguna.verifikasi_pin("9999"))
        self.assertTrue(pengguna.is_terkunci())

        # Bahkan PIN yang benar ditolak saat terkunci
        self.assertFalse(pengguna.verifikasi_pin("1234"))

        # Ganti PIN
        pengguna.reset_percobaan()
        self.assertFalse(pengguna.is_terkunci())
        self.assertTrue(pengguna.ganti_pin("1234", "5678"))
        self.assertTrue(pengguna.verifikasi_pin("5678"))

    def test_akun_saldo_tidak_boleh_negatif(self):
        """Uji saldo awal tidak boleh bernilai negatif."""
        with self.assertRaises(ValueError):
            Akun("Akun Minus", JenisAkun.TUNAI, saldo_awal=-1000)

    def test_akun_tambah_dan_kurang_saldo(self):
        """Uji penambahan dan pengurangan saldo dengan validasi."""
        akun = Akun("Dompet", JenisAkun.TUNAI, saldo_awal=50000)
        self.assertEqual(akun.saldo, 50000)

        # Nominal nol atau negatif ditolak
        with self.assertRaises(ValueError):
            akun.tambah_saldo(0)
        with self.assertRaises(ValueError):
            akun.kurangi_saldo(-500)

        akun.tambah_saldo(20000)
        self.assertEqual(akun.saldo, 70000)

        # Pengurangan saldo yang valid
        self.assertTrue(akun.kurangi_saldo(30000))
        self.assertEqual(akun.saldo, 40000)

        # Pengeluaran melebihi saldo ditolak (mengembalikan False)
        self.assertFalse(akun.kurangi_saldo(100000))
        self.assertEqual(akun.saldo, 40000)

        # Penyesuaian saldo (atur_saldo)
        akun.atur_saldo(100000)
        self.assertEqual(akun.saldo, 100000)
        akun.atur_saldo(25000)
        self.assertEqual(akun.saldo, 25000)
        with self.assertRaises(ValueError):
            akun.atur_saldo(-500)

    def test_polymorphism_transaksi(self):
        """Uji konsep Inheritance & Polymorphism pada Pemasukan dan Pengeluaran."""
        akun = Akun("Bank", JenisAkun.BANK, saldo_awal=100000)
        kategori_masuk = Kategori("Gaji", JenisKategori.PEMASUKAN)
        kategori_keluar = Kategori("Makan", JenisKategori.PENGELUARAN)

        pengelola = PengelolaKeuangan()
        pengelola.tambah_akun(akun)
        pengelola.tambah_kategori(kategori_masuk)
        pengelola.tambah_kategori(kategori_keluar)

        # Pemasukan memproses transaksi -> menambah saldo
        pemasukan = Pemasukan(
            nominal=50000,
            tanggal=date(2026, 11, 1),
            keterangan="Bonus",
            kategori=kategori_masuk,
            akun=akun
        )
        self.assertEqual(pemasukan.get_jenis(), "PEMASUKAN")
        berhasil = pengelola.catat_transaksi(pemasukan)
        self.assertTrue(berhasil)
        self.assertEqual(akun.saldo, 150000)

        # Pengeluaran memproses transaksi -> mengurangi saldo
        pengeluaran = Pengeluaran(
            nominal=30000,
            tanggal=date(2026, 11, 2),
            keterangan="Makan Siang",
            kategori=kategori_keluar,
            akun=akun
        )
        self.assertEqual(pengeluaran.get_jenis(), "PENGELUARAN")
        berhasil = pengelola.catat_transaksi(pengeluaran)
        self.assertTrue(berhasil)
        self.assertEqual(akun.saldo, 120000)

        # Pengeluaran melebihi saldo -> ditolak
        pengeluaran_besar = Pengeluaran(
            nominal=200000,
            tanggal=date(2026, 11, 3),
            keterangan="Beli Gadget",
            kategori=kategori_keluar,
            akun=akun
        )
        berhasil = pengelola.catat_transaksi(pengeluaran_besar)
        self.assertFalse(berhasil)
        self.assertEqual(akun.saldo, 120000)

        # Batalkan transaksi (mengembalikan saldo)
        pengeluaran.batalkan()
        self.assertEqual(akun.saldo, 150000)
        pemasukan.batalkan()
        self.assertEqual(akun.saldo, 100000)

    def test_anggaran_dan_peringatan(self):
        """Uji perhitungan batas anggaran dan status melebihi anggaran."""
        akun = Akun("Dompet", JenisAkun.TUNAI, saldo_awal=500000)
        kat = Kategori("Makan", JenisKategori.PENGELUARAN)
        anggaran = Anggaran(kategori=kat, batas=100000, bulan=11, tahun=2026)

        t1 = Pengeluaran(60000, date(2026, 11, 5), "Makan 1", kat, akun)
        akun.tambah_transaksi(t1)

        # Belum melebihi
        self.assertEqual(anggaran.hitung_terpakai(akun.daftar_transaksi), 60000)
        self.assertEqual(anggaran.hitung_sisa(akun.daftar_transaksi), 40000)
        self.assertFalse(anggaran.is_melebihi(akun.daftar_transaksi))

        # Tambah transaksi yang melewati batas
        t2 = Pengeluaran(50000, date(2026, 11, 10), "Makan 2", kat, akun)
        akun.tambah_transaksi(t2)

        self.assertEqual(anggaran.hitung_terpakai(akun.daftar_transaksi), 110000)
        self.assertEqual(anggaran.hitung_sisa(akun.daftar_transaksi), -10000)
        self.assertTrue(anggaran.is_melebihi(akun.daftar_transaksi))

    def test_laporan_bulanan(self):
        """Uji kalkulasi laporan bulanan dan selisih."""
        akun = Akun("Utama", JenisAkun.BANK, saldo_awal=1000000)
        kat_gaji = Kategori("Gaji", JenisKategori.PEMASUKAN)
        kat_makan = Kategori("Makan", JenisKategori.PENGELUARAN)
        kat_transport = Kategori("Transport", JenisKategori.PENGELUARAN)

        t1 = Pemasukan(3000000, date(2026, 11, 1), "Gaji", kat_gaji, akun)
        t2 = Pengeluaran(800000, date(2026, 11, 2), "Makan sebulan", kat_makan, akun)
        t3 = Pengeluaran(450000, date(2026, 11, 3), "Bensin", kat_transport, akun)
        # Transaksi bulan berbeda (tidak boleh masuk hitungan)
        t4 = Pengeluaran(200000, date(2026, 12, 1), "Makan Desember", kat_makan, akun)

        semua = [t1, t2, t3, t4]
        laporan = Laporan(bulan=11, tahun=2026, daftar_transaksi=semua)

        self.assertEqual(laporan.hitung_total_pemasukan(), 3000000)
        self.assertEqual(laporan.hitung_total_pengeluaran(), 1250000)
        self.assertEqual(laporan.hitung_selisih(), 1750000)

        ringkasan = laporan.ringkasan_per_kategori()
        self.assertIn(kat_makan.id_kategori, ringkasan)
        self.assertEqual(ringkasan[kat_makan.id_kategori]["total"], 800000)
        self.assertEqual(ringkasan[kat_makan.id_kategori]["persentase"], 64.0)

