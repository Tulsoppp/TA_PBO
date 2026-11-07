# DompetKu - Aplikasi Manajemen Keuangan Pribadi

Aplikasi web manajemen keuangan pribadi berbasis **Pemrograman Berorientasi Objek (PBO)** yang dikembangkan menggunakan **Python** dan framework **Django**, dengan basis data lokal **SQLite**.

Proyek ini dibangun berdasarkan dokumen [Proposal-PBO.pdf](file:///d:/SEMESTER%205/PBO/TA-PBO/Proposal-PBO.pdf) untuk mata kuliah **Pemrograman Berorientasi Obyek (IF 7C)**, Program Studi Teknik Informatika, Universitas Trunojoyo Madura (2026).

---

## 👥 Tim Pengembang (Kelompok)

| Nama Mahasiswa | NIM | Peran Utama | Tanggung Jawab |
|---|---|---|---|
| **Muhammad Ali Murtadho** | 240411100119 | Ketua & Pengembang Domain | Class `Pengguna`, `Akun`, `Transaksi`, `Pemasukan`, `Pengeluaran`, `PengelolaKeuangan`. Unit test domain & integrasi Git. |
| **Ahmad Labib Arifuddin** | 240411100152 | Pengembang Django & Data | Proyek Django, model ORM, `PenyimpananData`, SQLite, migrasi. Class `Kategori`, `Anggaran`, `Laporan`. View & ekspor CSV. |
| **Ahmad Maulana Ishaq** | 240411100157 | Pengembang Antarmuka & Dok. | Template HTML & CSS mandiri (luring), tata letak sidebar responsif, view transaksi & anggaran, dokumentasi & pengujian. |

**Dosen Pengampu**: Dr. Ach. Khozaimi S.Kom., M.Kom

---

## 🏛️ Penerapan Konsep PBO

Aplikasi memisahkan logika bisnis (*Domain Layer*) secara murni (*pure Python*) agar konsep PBO dapat diuji dan dievaluasi secara independen:

1. **Encapsulation (Enkapsulasi)**:
   - Atribut sensitif seperti `__saldo` pada [`Akun`](file:///d:/SEMESTER%205/PBO/TA-PBO/dompetku/domain/akun.py) dan `__pin` pada [`Pengguna`](file:///d:/SEMESTER%205/PBO/TA-PBO/dompetku/domain/pengguna.py) dilindungi dengan *name mangling* (`__`).
   - Saldo hanya dapat diubah melalui `tambah_saldo()` dan `kurangi_saldo()` dengan validasi ketat (nominal harus > 0 dan saldo tidak boleh negatif).
   - PIN dilindungi dalam bentuk hash SHA-256 dan dilengkapi logika proteksi penguncian sementara 5 menit setelah 3 kali gagal.

2. **Inheritance (Pewarisan)**:
   - [`Transaksi`](file:///d:/SEMESTER%205/PBO/TA-PBO/dompetku/domain/transaksi.py) dirancang sebagai *Abstract Base Class* (`ABC`) dengan modul `abc`.
   - Turunannya, yaitu [`Pemasukan`](file:///d:/SEMESTER%205/PBO/TA-PBO/dompetku/domain/transaksi.py) dan [`Pengeluaran`](file:///d:/SEMESTER%205/PBO/TA-PBO/dompetku/domain/transaksi.py), mewarisi seluruh atribut transaksi dasar dan mengimplementasikan method abstrak yang diwajibkan.

3. **Polymorphism (Polimorfisme)**:
   - Diterapkan melalui *method overriding* pada `proses_transaksi()`, `batalkan()`, dan `get_jenis()`.
   - Pada [`PengelolaKeuangan`](file:///d:/SEMESTER%205/PBO/TA-PBO/dompetku/domain/manager.py), method `catat_transaksi(t: Transaksi)` menggunakan *dynamic dispatch* untuk mengeksekusi logika transaksi yang tepat tanpa perlu percabangan kondisi `if/else` berdasarkan jenis.

4. **Hubungan Antar-Class**:
   - **Komposisi**: `PengelolaKeuangan` berkomposisi dengan `Akun`, `Kategori`, dan `Anggaran`. `Akun` berkomposisi dengan daftar `Transaksi`.
   - **Asosiasi**: Relasi `Transaksi` dengan `Kategori` dan `Akun`.
   - **Dependensi**: `PengelolaKeuangan` bergantung pada `PenyimpananData` dan `Laporan`.

---

## 🏗️ Arsitektur Aplikasi 5 Lapisan

Aplikasi mengimplementasikan arsitektur bersih 5 lapisan:
1. **Template**: Antarmuka HTML5 dan CSS lokal (tidak tergantung CDN internet).
2. **View dan URL**: Routing dan controller Django yang menghubungkan permintaan pengguna ke Domain.
3. **Domain**: Model PBO murni (`Pengguna`, `Akun`, `Transaksi`, `Anggaran`, `Laporan`, dll).
4. **Penyimpanan**: Class `PenyimpananData` dan Model ORM Django sebagai jembatan *Data Mapper*.
5. **Basis Data**: SQLite (`db.sqlite3`).

---

## 🚀 Cara Menjalankan Aplikasi

### 1. Kebutuhan Sistem
- Python 3.10+
- Django 5.x+ (atau Django 6.x)

### 2. Jalankan Migrasi Basis Data (Bila Diperlukan)
```bash
python manage.py migrate
```

### 3. Jalankan Server Lokal
```bash
python manage.py runserver
```

Akses aplikasi melalui peramban web di:
👉 **`http://127.0.0.1:8000/`** atau **`http://localhost:8000/`**

### 4. Kredensial Masuk Awal
- **PIN Default**: `1234`
- Sisa kuota kesalahan: 3 kali (akan terkunci otomatis selama 5 menit jika salah 3 kali berturut-turut).
- Anda dapat mengganti PIN sewaktu-waktu di menu **Keamanan -> Ganti PIN**.

---

## 🧪 Menjalankan Pengujian (Unit Tests)

Seluruh logika domain PBO dan alur view Django telah diuji dengan suite pengujian otomatis:
```bash
python manage.py test
```
*Hasil: 12 tests OK (100% lulus).*

---

## 📑 Daftar Rute URL & Fitur

| Halaman | Rute URL | Use Case / Kebutuhan Fungsional |
|---|---|---|
| **Login PIN** | `/login/` | KF-01, KF-02 (Autentikasi & Penguncian) |
| **Dashboard** | `/` | KF-13 (Ringkasan Saldo & Anggaran) |
| **Ganti PIN** | `/pengaturan/pin/` | KF-03 (Ubah PIN pengguna) |
| **Kelola Akun** | `/akun/` | KF-04 (Tambah/Ubah/Hapus Akun & Saldo) |
| **Kelola Kategori** | `/kategori/` | KF-05 (Kategori Pemasukan & Pengeluaran) |
| **Catat Transaksi** | `/transaksi/tambah/` | KF-06, KF-07, KF-08, KF-12 (Pemasukan, Pengeluaran & Peringatan Anggaran) |
| **Riwayat Transaksi** | `/transaksi/` | KF-09, KF-10, KF-13, KF-14 (Filter, Cari, Ubah, Hapus) |
| **Anggaran** | `/anggaran/` | KF-11, KF-12 (Batas Bulanan & Status Terlampaui) |
| **Laporan Bulanan** | `/laporan/` | KF-15 (Rekapitulasi Bulanan & Kategori) |
| **Ekspor CSV** | `/laporan/ekspor/` | KF-16 (Unduh Laporan Format CSV) |
| **Keluar (Kunci)** | `/logout/` | Menutup sesi aktif |

