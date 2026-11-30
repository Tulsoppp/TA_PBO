from datetime import date, datetime
from typing import Optional
from django.db import transaction

from .enums import JenisAkun, JenisKategori
from .pengguna import Pengguna
from .kategori import Kategori
from .akun import Akun
from .transaksi import Transaksi, Pemasukan, Pengeluaran
from .anggaran import Anggaran
from .manager import PengelolaKeuangan

class PenyimpananData:
    """
    Class PenyimpananData bertugas menerjemahkan objek domain ke baris basis data (SQLite)
    dan sebaliknya melalui model ORM Django.
    """
    def __init__(self, nama_database: str = "db.sqlite3"):
        self.__nama_database = nama_database

    @property
    def nama_database(self) -> str:
        return self.__nama_database

    def muat(self) -> PengelolaKeuangan:
        """
        Memuat seluruh data dari basis data SQLite melalui ORM dan mengonstruksi
        objek PengelolaKeuangan dengan seluruh relasi domain lengkap.
        """
        from dompetku.models import (
            PenggunaModel, KategoriModel, AkunModel, AnggaranModel, TransaksiModel
        )

        # 1. Muat Pengguna
        user_model = PenggunaModel.objects.first()
        if not user_model:
            # Inisialisasi awal jika basis data masih kosong
            return self.inisialisasi_data_awal()

        pengguna = Pengguna(
            nama=user_model.nama,
            pin=user_model.pin,
            id_pengguna=user_model.id_pengguna,
            pin_is_hash=True,
            percobaan_gagal=user_model.percobaan_gagal,
            terkunci_hingga=user_model.terkunci_hingga
        )

        pengelola = PengelolaKeuangan(pengguna=pengguna)

        # 2. Muat Kategori
        dict_kategori = {}
        for kat_model in KategoriModel.objects.all():
            kategori_obj = Kategori(
                nama=kat_model.nama,
                jenis=JenisKategori(kat_model.jenis),
                id_kategori=kat_model.id_kategori
            )
            dict_kategori[kategori_obj.id_kategori] = kategori_obj
            pengelola.tambah_kategori(kategori_obj)

        # 3. Muat Akun
        dict_akun = {}
        for a_model in AkunModel.objects.all():
            akun_obj = Akun(
                nama_akun=a_model.nama_akun,
                jenis=JenisAkun(a_model.jenis),
                saldo_awal=a_model.saldo,
                id_akun=a_model.id_akun
            )
            dict_akun[akun_obj.id_akun] = akun_obj
            pengelola.tambah_akun(akun_obj)

        # 4. Muat Transaksi (membuat objek Pemasukan atau Pengeluaran sesuai jenis)
        for t_model in TransaksiModel.objects.all().order_by('tanggal', 'created_at'):
            akun = dict_akun.get(t_model.akun_id)
            kategori = dict_kategori.get(t_model.kategori_id)

            if akun and kategori:
                if t_model.jenis == "PEMASUKAN":
                    transaksi = Pemasukan(
                        nominal=t_model.nominal,
                        tanggal=t_model.tanggal,
                        keterangan=t_model.keterangan,
                        kategori=kategori,
                        akun=akun,
                        id_transaksi=t_model.id_transaksi
                    )
                else:
                    transaksi = Pengeluaran(
                        nominal=t_model.nominal,
                        tanggal=t_model.tanggal,
                        keterangan=t_model.keterangan,
                        kategori=kategori,
                        akun=akun,
                        id_transaksi=t_model.id_transaksi
                    )
                akun.tambah_transaksi(transaksi)

        # 5. Muat Anggaran
        for ang_model in AnggaranModel.objects.all():
            kategori = dict_kategori.get(ang_model.kategori_id)
            if kategori:
                anggaran = Anggaran(
                    kategori=kategori,
                    batas=ang_model.batas,
                    bulan=ang_model.bulan,
                    tahun=ang_model.tahun,
                    id_anggaran=ang_model.id_anggaran
                )
                pengelola.tambah_anggaran(anggaran)

        # Pulihkan anggaran default jika kosong karena pemuatan sebelumnya
        if not pengelola.daftar_anggaran:
            now = datetime.now()
            kat_makan = next((k for k in pengelola.daftar_kategori if k.get_nama() == "Makan"), None)
            kat_trans = next((k for k in pengelola.daftar_kategori if k.get_nama() == "Transport"), None)
            kat_hibur = next((k for k in pengelola.daftar_kategori if k.get_nama() == "Hiburan"), None)
            if kat_makan:
                pengelola.atur_anggaran(kat_makan, 800000.0, now.month, now.year)
            if kat_trans:
                pengelola.atur_anggaran(kat_trans, 450000.0, now.month, now.year)
            if kat_hibur:
                pengelola.atur_anggaran(kat_hibur, 300000.0, now.month, now.year)
            self.simpan(pengelola)

        return pengelola

    def simpan(self, pengelola: PengelolaKeuangan) -> None:
        """
        Menyimpan seluruh keadaan objek PengelolaKeuangan ke dalam basis data SQLite.
        """
        from dompetku.models import (
            PenggunaModel, KategoriModel, AkunModel, AnggaranModel, TransaksiModel
        )

        with transaction.atomic():
            # 1. Simpan Pengguna
            if pengelola.pengguna:
                p = pengelola.pengguna
                PenggunaModel.objects.update_or_create(
                    id_pengguna=p.id_pengguna,
                    defaults={
                        'nama': p.nama,
                        'pin': p.pin_hash,
                        'percobaan_gagal': p.percobaan_gagal,
                        'terkunci_hingga': p.terkunci_hingga
                    }
                )

            # 2. Simpan Kategori
            kategori_ids = []
            for k in pengelola.daftar_kategori:
                kategori_ids.append(k.id_kategori)
                KategoriModel.objects.update_or_create(
                    id_kategori=k.id_kategori,
                    defaults={
                        'nama': k.get_nama(),
                        'jenis': k.get_jenis().value
                    }
                )
            # Hapus kategori yang sudah tidak ada di domain
            KategoriModel.objects.exclude(id_kategori__in=kategori_ids).delete()

            # 3. Simpan Akun
            akun_ids = []
            for a in pengelola.daftar_akun:
                akun_ids.append(a.id_akun)
                AkunModel.objects.update_or_create(
                    id_akun=a.id_akun,
                    defaults={
                        'nama_akun': a.nama_akun,
                        'jenis': a.jenis.value,
                        'saldo': a.saldo
                    }
                )
            AkunModel.objects.exclude(id_akun__in=akun_ids).delete()

            # 4. Simpan Transaksi
            semua_transaksi = pengelola.get_semua_transaksi()
            transaksi_ids = []
            for t in semua_transaksi:
                transaksi_ids.append(t.id_transaksi)
                TransaksiModel.objects.update_or_create(
                    id_transaksi=t.id_transaksi,
                    defaults={
                        'nominal': t.nominal,
                        'tanggal': t.tanggal,
                        'keterangan': t.keterangan,
                        'jenis': t.get_jenis(),
                        'kategori_id': t.kategori.id_kategori,
                        'akun_id': t.akun.id_akun
                    }
                )
            TransaksiModel.objects.exclude(id_transaksi__in=transaksi_ids).delete()

            # 5. Simpan Anggaran
            anggaran_ids = []
            for ang in pengelola.daftar_anggaran:
                anggaran_ids.append(ang.id_anggaran)
                AnggaranModel.objects.update_or_create(
                    id_anggaran=ang.id_anggaran,
                    defaults={
                        'kategori_id': ang.kategori.id_kategori,
                        'batas': ang.batas,
                        'bulan': ang.bulan,
                        'tahun': ang.tahun
                    }
                )
            AnggaranModel.objects.exclude(id_anggaran__in=anggaran_ids).delete()

    def inisialisasi_data_awal(self) -> PengelolaKeuangan:
        """
        Membuat data awal aplikasi berdasarkan contoh dan rancangan pada proposal Bab III & IV.
        PIN awal default: 1234
        """
        from dompetku.models import (
            PenggunaModel, KategoriModel, AkunModel, AnggaranModel, TransaksiModel
        )

        pengguna = Pengguna(nama="Andi", pin="1234")
        pengelola = PengelolaKeuangan(pengguna=pengguna)

        # Kategori Pengeluaran
        kat_makan = Kategori("Makan", JenisKategori.PENGELUARAN)
        kat_transport = Kategori("Transport", JenisKategori.PENGELUARAN)
        kat_pendidikan = Kategori("Pendidikan", JenisKategori.PENGELUARAN)
        kat_hiburan = Kategori("Hiburan", JenisKategori.PENGELUARAN)
        kat_belanja = Kategori("Belanja", JenisKategori.PENGELUARAN)
        kat_tagihan = Kategori("Tagihan", JenisKategori.PENGELUARAN)

        # Kategori Pemasukan
        kat_gaji = Kategori("Gaji", JenisKategori.PEMASUKAN)
        kat_kiriman = Kategori("Kiriman Orang Tua", JenisKategori.PEMASUKAN)
        kat_bonus = Kategori("Bonus", JenisKategori.PEMASUKAN)

        for k in [kat_makan, kat_transport, kat_pendidikan, kat_hiburan, kat_belanja, kat_tagihan, kat_gaji, kat_kiriman, kat_bonus]:
            pengelola.tambah_kategori(k)

        # Akun sesuai Gambar 4.2 pada Proposal
        # Total Rp 4.250.000 (Tunai 250.000, Bank 3.500.000, E-Wallet 500.000)
        akun_tunai = Akun("Dompet Tunai", JenisAkun.TUNAI, saldo_awal=250000.0)
        akun_bank = Akun("Rekening BCA", JenisAkun.BANK, saldo_awal=3500000.0)
        akun_ewallet = Akun("GoPay", JenisAkun.EWALLET, saldo_awal=500000.0)

        for a in [akun_tunai, akun_bank, akun_ewallet]:
            pengelola.tambah_akun(a)

        now = datetime.now()
        cur_month = now.month
        cur_year = now.year

        # Anggaran bulan berjalan
        pengelola.atur_anggaran(kat_makan, batas=800000.0, bulan=cur_month, tahun=cur_year)
        pengelola.atur_anggaran(kat_transport, batas=450000.0, bulan=cur_month, tahun=cur_year)
        pengelola.atur_anggaran(kat_hiburan, batas=300000.0, bulan=cur_month, tahun=cur_year)

        # Juga siapkan untuk November 2026 jika berbeda, agar persis sesuai data proposal
        if cur_month != 11 or cur_year != 2026:
            pengelola.atur_anggaran(kat_makan, batas=800000.0, bulan=11, tahun=2026)
            pengelola.atur_anggaran(kat_transport, batas=450000.0, bulan=11, tahun=2026)
            pengelola.atur_anggaran(kat_hiburan, batas=300000.0, bulan=11, tahun=2026)

        # Tambahkan transaksi contoh sesuai Gambar 4.2 & Bab III
        # 1. Pemasukan Gaji Rp 3.000.000 (Bank)
        t_gaji = Pemasukan(3000000.0, date(cur_year, cur_month, 1), "Gaji Bulanan", kat_gaji, akun_bank)
        akun_bank.tambah_transaksi(t_gaji)

        # 2. Pengeluaran Makan siang Rp 25.000 (Tunai)
        t_makan = Pengeluaran(25000.0, date(cur_year, cur_month, 1), "Makan siang", kat_makan, akun_tunai)
        akun_tunai.tambah_transaksi(t_makan)

        # 3. Pengeluaran Ojek online Rp 18.000 (E-Wallet)
        t_ojek = Pengeluaran(18000.0, date(cur_year, cur_month, 2), "Ojek online", kat_transport, akun_ewallet)
        akun_ewallet.tambah_transaksi(t_ojek)

        # Simpan ke SQLite
        self.simpan(pengelola)
        return pengelola

