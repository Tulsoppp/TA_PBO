from datetime import date
from django.test import TestCase, Client
from django.urls import reverse

from dompetku.domain.storage import PenyimpananData
from dompetku.domain.enums import JenisAkun, JenisKategori
from dompetku.domain.kategori import Kategori
from dompetku.domain.akun import Akun
from dompetku.domain.pengguna import Pengguna

class DompetKuViewsTests(TestCase):
    def setUp(self):
        self.client = Client()
        # Inisialisasi data awal
        self.storage = PenyimpananData()
        self.pengelola = self.storage.muat()

    def test_akses_tanpa_login_dialihkan_ke_login(self):
        """Uji keamanan: seluruh halaman tidak dapat diakses tanpa login PIN."""
        halaman_terproteksi = [
            'dompetku:dashboard',
            'dompetku:akun_list',
            'dompetku:kategori_list',
            'dompetku:transaksi_tambah',
            'dompetku:transaksi_riwayat',
            'dompetku:anggaran',
            'dompetku:laporan',
            'dompetku:ganti_pin',
        ]
        for url_name in halaman_terproteksi:
            url = reverse(url_name)
            response = self.client.get(url)
            self.assertEqual(response.status_code, 302, f"URL {url} harus redirect 302 jika belum login")
            self.assertIn(reverse('dompetku:login'), response.url)

    def test_login_pin_berhasil(self):
        """Uji login dengan PIN yang benar ('1234')."""
        response = self.client.post(reverse('dompetku:login'), {'pin': '1234'}, follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(self.client.session.get('pin_authenticated'))
        self.assertTemplateUsed(response, 'dompetku/dashboard.html')

    def test_login_pin_salah_dan_penguncian(self):
        """Uji 3 kali PIN salah mengakibatkan penguncian sistem selama 5 menit."""
        login_url = reverse('dompetku:login')

        # Percobaan 1
        r1 = self.client.post(login_url, {'pin': '0000'})
        self.assertContains(r1, "Sisa percobaan: 2")

        # Percobaan 2
        r2 = self.client.post(login_url, {'pin': '1111'})
        self.assertContains(r2, "Sisa percobaan: 1")

        # Percobaan 3 -> Terkunci
        r3 = self.client.post(login_url, {'pin': '9999'})
        self.assertContains(r3, "Aplikasi terkunci")

        # Saat terkunci, PIN yang benar pun ditolak
        r4 = self.client.post(login_url, {'pin': '1234'})
        self.assertContains(r4, "Aplikasi terkunci")

    def test_catat_pemasukan_dan_pengeluaran(self):
        """Uji alur pencatatan transaksi pemasukan dan pengeluaran."""
        # Login terlebih dahulu
        self.client.post(reverse('dompetku:login'), {'pin': '1234'})

        # Ambil akun Tunai
        akun_tunai = [a for a in self.pengelola.daftar_akun if a.nama_akun == "Dompet Tunai"][0]
        kat_gaji = [k for k in self.pengelola.daftar_kategori if k.get_nama() == "Gaji"][0]
        kat_makan = [k for k in self.pengelola.daftar_kategori if k.get_nama() == "Makan"][0]

        saldo_awal = akun_tunai.saldo

        # 1. Catat Pemasukan Rp 100.000
        resp_pemasukan = self.client.post(reverse('dompetku:transaksi_tambah'), {
            'jenis': 'PEMASUKAN',
            'nominal': '100000',
            'tanggal': '2026-11-05',
            'akun': akun_tunai.id_akun,
            'kategori': kat_gaji.id_kategori,
            'keterangan': 'Bonus Uang Saku'
        }, follow=True)
        self.assertEqual(resp_pemasukan.status_code, 200)

        # Cek saldo bertambah
        p_reload = self.storage.muat()
        akun_reload = p_reload.get_akun(akun_tunai.id_akun)
        self.assertEqual(akun_reload.saldo, saldo_awal + 100000)

        # 2. Catat Pengeluaran Rp 50.000
        resp_pengeluaran = self.client.post(reverse('dompetku:transaksi_tambah'), {
            'jenis': 'PENGELUARAN',
            'nominal': '50000',
            'tanggal': '2026-11-06',
            'akun': akun_tunai.id_akun,
            'kategori': kat_makan.id_kategori,
            'keterangan': 'Makan Malam'
        }, follow=True)
        self.assertEqual(resp_pengeluaran.status_code, 200)

        p_reload2 = self.storage.muat()
        akun_reload2 = p_reload2.get_akun(akun_tunai.id_akun)
        self.assertEqual(akun_reload2.saldo, saldo_awal + 100000 - 50000)

    def test_pengeluaran_melebihi_saldo_ditolak(self):
        """Uji bahwa pengeluaran yang melebihi saldo akun ditolak oleh sistem (KF-08)."""
        self.client.post(reverse('dompetku:login'), {'pin': '1234'})
        akun_tunai = [a for a in self.pengelola.daftar_akun if a.nama_akun == "Dompet Tunai"][0]
        kat_makan = [k for k in self.pengelola.daftar_kategori if k.get_nama() == "Makan"][0]

        saldo_sebelum = akun_tunai.saldo
        nominal_berlebih = saldo_sebelum + 5000000  # Melebihi saldo

        response = self.client.post(reverse('dompetku:transaksi_tambah'), {
            'jenis': 'PENGELUARAN',
            'nominal': str(nominal_berlebih),
            'tanggal': '2026-11-07',
            'akun': akun_tunai.id_akun,
            'kategori': kat_makan.id_kategori,
            'keterangan': 'Beli Laptop (Melebihi saldo tunai)'
        })

        self.assertContains(response, "Saldo pada akun")
        # Saldo tidak berubah
        p_reload = self.storage.muat()
        self.assertEqual(p_reload.get_akun(akun_tunai.id_akun).saldo, saldo_sebelum)

    def test_ekspor_laporan_csv(self):
        """Uji fitur ekspor laporan bulanan ke berkas CSV (KF-16)."""
        self.client.post(reverse('dompetku:login'), {'pin': '1234'})
        response = self.client.get(reverse('dompetku:laporan_ekspor') + '?bulan=11&tahun=2026')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'text/csv; charset=utf-8')
        self.assertIn('attachment; filename="Laporan_DompetKu_11_2026.csv"', response['Content-Disposition'])
        content = response.content.decode('utf-8')
        self.assertIn('LAPORAN KEUANGAN BULANAN - DOMPETKU', content)
        self.assertIn('RINGKASAN', content)

    def test_grafik_dashboard_dan_laporan_bulanan(self):
        """Uji data grafik pemasukan/pengeluaran dan doughnut kategori pada dashboard serta laporan bulan terpilih."""
        self.client.post(reverse('dompetku:login'), {'pin': '1234'})

        akun_tunai = [a for a in self.pengelola.daftar_akun if a.nama_akun == "Dompet Tunai"][0]
        kat_gaji = [k for k in self.pengelola.daftar_kategori if k.get_nama() == "Gaji"][0]
        kat_makan = [k for k in self.pengelola.daftar_kategori if k.get_nama() == "Makan"][0]

        # Tambahkan pemasukan & pengeluaran pada bulan berjalan dan November 2026
        today_str = date.today().strftime('%Y-%m-%d')
        self.client.post(reverse('dompetku:transaksi_tambah'), {
            'jenis': 'PEMASUKAN',
            'nominal': '150000',
            'tanggal': today_str,
            'akun': akun_tunai.id_akun,
            'kategori': kat_gaji.id_kategori,
            'keterangan': 'Pemasukan Bulan Ini'
        })
        self.client.post(reverse('dompetku:transaksi_tambah'), {
            'jenis': 'PENGELUARAN',
            'nominal': '30000',
            'tanggal': today_str,
            'akun': akun_tunai.id_akun,
            'kategori': kat_makan.id_kategori,
            'keterangan': 'Makan Bulan Ini'
        })
        self.client.post(reverse('dompetku:transaksi_tambah'), {
            'jenis': 'PEMASUKAN',
            'nominal': '200000',
            'tanggal': '2026-11-05',
            'akun': akun_tunai.id_akun,
            'kategori': kat_gaji.id_kategori,
            'keterangan': 'Gaji Nov'
        })
        self.client.post(reverse('dompetku:transaksi_tambah'), {
            'jenis': 'PENGELUARAN',
            'nominal': '45000',
            'tanggal': '2026-11-12',
            'akun': akun_tunai.id_akun,
            'kategori': kat_makan.id_kategori,
            'keterangan': 'Makan Nov'
        })

        # Dashboard harus menyertakan chart_data bulan berjalan dan script charts.js
        dash_resp = self.client.get(reverse('dompetku:dashboard'))
        self.assertEqual(dash_resp.status_code, 200)
        dash_chart = dash_resp.context['chart_data']
        self.assertTrue(dash_chart['has_cashflow_data'])
        self.assertTrue(dash_chart['has_expense_data'])
        self.assertGreaterEqual(dash_chart['total_pengeluaran'], 30000)
        self.assertContains(dash_resp, 'dompetkuChartData')
        self.assertContains(dash_resp, 'charts.js')

        # Laporan bulan November 2026 harus memfilter data November 2026
        lap_resp = self.client.get(reverse('dompetku:laporan') + '?bulan=11&tahun=2026')
        self.assertEqual(lap_resp.status_code, 200)
        chart_data = lap_resp.context['chart_data']
        self.assertEqual(chart_data['periode'], 'November 2026')
        self.assertTrue(chart_data['has_cashflow_data'])
        self.assertTrue(chart_data['has_expense_data'])
        self.assertEqual(sum(chart_data['pemasukan_mingguan']), chart_data['total_pemasukan'])
        self.assertEqual(sum(chart_data['pengeluaran_mingguan']), chart_data['total_pengeluaran'])
        self.assertEqual(chart_data['pengeluaran_kategori'][0]['nama'], 'Makan')
        self.assertContains(lap_resp, 'dompetkuChartData')
        self.assertContains(lap_resp, 'charts.js')

