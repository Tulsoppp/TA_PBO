from django.urls import path
from . import views

app_name = 'dompetku'

urlpatterns = [
    # Autentikasi PIN & Dashboard
    path('', views.dashboard_view, name='dashboard'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('pengaturan/pin/', views.ganti_pin_view, name='ganti_pin'),

    # Kelola Akun
    path('akun/', views.akun_list_view, name='akun_list'),
    path('akun/tambah/', views.akun_tambah_view, name='akun_tambah'),
    path('akun/<str:id_akun>/ubah/', views.akun_ubah_view, name='akun_ubah'),
    path('akun/<str:id_akun>/hapus/', views.akun_hapus_view, name='akun_hapus'),

    # Kelola Kategori
    path('kategori/', views.kategori_list_view, name='kategori_list'),
    path('kategori/tambah/', views.kategori_tambah_view, name='kategori_tambah'),
    path('kategori/<str:id_kategori>/ubah/', views.kategori_ubah_view, name='kategori_ubah'),
    path('kategori/<str:id_kategori>/hapus/', views.kategori_hapus_view, name='kategori_hapus'),

    # Transaksi
    path('transaksi/tambah/', views.transaksi_tambah_view, name='transaksi_tambah'),
    path('transaksi/', views.transaksi_riwayat_view, name='transaksi_riwayat'),
    path('transaksi/<str:id_transaksi>/ubah/', views.transaksi_ubah_view, name='transaksi_ubah'),
    path('transaksi/<str:id_transaksi>/hapus/', views.transaksi_hapus_view, name='transaksi_hapus'),

    # Anggaran
    path('anggaran/', views.anggaran_view, name='anggaran'),
    path('anggaran/atur/', views.anggaran_atur_view, name='anggaran_atur'),
    path('anggaran/<str:id_anggaran>/hapus/', views.anggaran_hapus_view, name='anggaran_hapus'),

    # Laporan
    path('laporan/', views.laporan_view, name='laporan'),
    path('laporan/ekspor/', views.laporan_ekspor_csv_view, name='laporan_ekspor'),
]

