from calendar import monthrange
from datetime import date, datetime
import csv
from functools import wraps
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, JsonResponse
from django.contrib import messages

from .domain.storage import PenyimpananData
from .domain.enums import JenisAkun, JenisKategori
from .domain.pengguna import Pengguna
from .domain.akun import Akun
from .domain.kategori import Kategori
from .domain.transaksi import Pemasukan, Pengeluaran

NAMA_BULAN_ID = [
    "", "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember"
]

DAFTAR_BULAN_CHOICES = [
    (i, NAMA_BULAN_ID[i]) for i in range(1, 13)
]


def _build_monthly_chart_data(pengelola, bulan: int, tahun: int) -> dict:
    """Siapkan data grafik arus kas mingguan dan doughnut pengeluaran kategori untuk periode bulan tertentu."""
    laporan = pengelola.buat_laporan(bulan, tahun)
    last_day = monthrange(tahun, bulan)[1]
    labels = [
        "Minggu 1 (1-7)",
        "Minggu 2 (8-14)",
        "Minggu 3 (15-21)",
        f"Minggu 4 (22-{last_day})",
    ]
    pemasukan_mingguan = [0.0, 0.0, 0.0, 0.0]
    pengeluaran_mingguan = [0.0, 0.0, 0.0, 0.0]

    for trx in laporan.daftar_transaksi:
        idx = min((trx.tanggal.day - 1) // 7, 3)
        if trx.get_jenis() == "PEMASUKAN":
            pemasukan_mingguan[idx] += trx.nominal
        else:
            pengeluaran_mingguan[idx] += trx.nominal

    total_pemasukan = laporan.hitung_total_pemasukan()
    total_pengeluaran = laporan.hitung_total_pengeluaran()

    pengeluaran_kategori = [
        {
            "nama": item["nama"],
            "total": item["total"],
            "persentase": item["persentase"],
        }
        for item in laporan.ringkasan_per_kategori().values()
        if item["jenis"] == "PENGELUARAN" and item["total"] > 0
    ]

    return {
        "periode": f"{NAMA_BULAN_ID[bulan]} {tahun}",
        "labels": labels,
        "pemasukan_mingguan": pemasukan_mingguan,
        "pengeluaran_mingguan": pengeluaran_mingguan,
        "total_pemasukan": total_pemasukan,
        "total_pengeluaran": total_pengeluaran,
        "has_cashflow_data": (total_pemasukan > 0 or total_pengeluaran > 0),
        "pengeluaran_kategori": pengeluaran_kategori,
        "has_expense_data": len(pengeluaran_kategori) > 0,
    }


def get_storage():
    return PenyimpananData()

def pin_required(view_func):
    """Decorator untuk memastikan pengguna sudah terautentikasi PIN."""
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.session.get('pin_authenticated', False):
            return redirect('dompetku:login')
        return view_func(request, *args, **kwargs)
    return _wrapped_view

# ==========================================
# 1. AUTENTIKASI PIN & PENGATURAN PIN
# ==========================================

def login_view(request):
    storage = get_storage()
    pengelola = storage.muat()
    pengguna = pengelola.pengguna

    # Jika sudah login, langsung ke dashboard
    if request.session.get('pin_authenticated', False):
        return redirect('dompetku:dashboard')

    pesan_error = None
    terkunci = False
    sisa_percobaan = None
    sisa_waktu = 0

    if pengguna.is_terkunci():
        terkunci = True
        sisa_waktu = pengguna.sisa_waktu_kunci_detik()
        pesan_error = f"Aplikasi terkunci sementara karena salah PIN 3 kali berturut-turut. Tunggu {sisa_waktu} detik lagi."
    elif request.method == 'POST':
        pin_input = request.POST.get('pin', '').strip()
        if not pin_input:
            pesan_error = "Silakan masukkan PIN Anda."
        else:
            berhasil = pengguna.verifikasi_pin(pin_input)
            storage.simpan(pengelola)

            if berhasil:
                request.session['pin_authenticated'] = True
                request.session['user_name'] = pengguna.nama
                return redirect('dompetku:dashboard')
            else:
                if pengguna.is_terkunci():
                    terkunci = True
                    sisa_waktu = pengguna.sisa_waktu_kunci_detik()
                    pesan_error = "PIN salah 3 kali! Aplikasi terkunci sementara selama 5 menit."
                else:
                    sisa = Pengguna.MAKS_PERCOBAAN - pengguna.percobaan_gagal
                    pesan_error = f"PIN salah. Sisa percobaan: {sisa}"
                    sisa_percobaan = sisa

    context = {
        'pengguna': pengguna,
        'pesan_error': pesan_error,
        'terkunci': terkunci,
        'sisa_percobaan': sisa_percobaan,
        'sisa_waktu': sisa_waktu,
    }
    return render(request, 'dompetku/login.html', context)


def logout_view(request):
    request.session.flush()
    return redirect('dompetku:login')


@pin_required
def ganti_pin_view(request):
    storage = get_storage()
    pengelola = storage.muat()
    pengguna = pengelola.pengguna

    if request.method == 'POST':
        pin_lama = request.POST.get('pin_lama', '').strip()
        pin_baru = request.POST.get('pin_baru', '').strip()
        pin_konfirmasi = request.POST.get('pin_konfirmasi', '').strip()

        if not pin_lama or not pin_baru:
            messages.error(request, "Semua field PIN harus diisi.")
        elif pin_baru != pin_konfirmasi:
            messages.error(request, "Konfirmasi PIN baru tidak cocok.")
        elif len(pin_baru) < 4:
            messages.error(request, "PIN baru minimal harus 4 angka/karakter.")
        else:
            try:
                berhasil = pengguna.ganti_pin(pin_lama, pin_baru)
                if berhasil:
                    storage.simpan(pengelola)
                    messages.success(request, "PIN berhasil diubah. Gunakan PIN baru saat login berikutnya.")
                    return redirect('dompetku:dashboard')
                else:
                    messages.error(request, "PIN lama yang Anda masukkan salah.")
            except ValueError as e:
                messages.error(request, str(e))

    return render(request, 'dompetku/pengaturan/pin.html', {
        'pengguna': pengguna
    })


# ==========================================
# 2. DASHBOARD
# ==========================================

@pin_required
def dashboard_view(request):
    storage = get_storage()
    pengelola = storage.muat()
    now = datetime.now()

    # Hitung data saldo per jenis akun
    total_saldo = pengelola.total_saldo()
    saldo_tunai = sum(a.saldo for a in pengelola.daftar_akun if a.jenis == JenisAkun.TUNAI)
    saldo_bank = sum(a.saldo for a in pengelola.daftar_akun if a.jenis == JenisAkun.BANK)
    saldo_ewallet = sum(a.saldo for a in pengelola.daftar_akun if a.jenis == JenisAkun.EWALLET)

    # Ambil transaksi terbaru (maksimal 7 transaksi)
    semua_transaksi = pengelola.get_semua_transaksi()
    transaksi_terbaru = semua_transaksi[:7]

    # Ambil status anggaran bulan berjalan
    cur_month = now.month
    cur_year = now.year
    anggaran_list = []
    for ang in pengelola.daftar_anggaran:
        if ang.bulan == cur_month and ang.tahun == cur_year:
            terpakai = ang.hitung_terpakai(semua_transaksi)
            persen = ang.persentase_terpakai(semua_transaksi)
            melebihi = ang.is_melebihi(semua_transaksi)
            anggaran_list.append({
                'anggaran': ang,
                'kategori': ang.kategori.get_nama(),
                'batas': ang.batas,
                'terpakai': terpakai,
                'sisa': ang.hitung_sisa(semua_transaksi),
                'persentase': persen,
                'melebihi': melebihi,
            })

    # Jika anggaran bulan berjalan belum ada, tampilkan anggaran yang tersedia (misal Nov 2026 dari sample)
    if not anggaran_list and pengelola.daftar_anggaran:
        sample_ang = pengelola.daftar_anggaran[0]
        for ang in pengelola.daftar_anggaran:
            if ang.bulan == sample_ang.bulan and ang.tahun == sample_ang.tahun:
                terpakai = ang.hitung_terpakai(semua_transaksi)
                persen = ang.persentase_terpakai(semua_transaksi)
                melebihi = ang.is_melebihi(semua_transaksi)
                anggaran_list.append({
                    'anggaran': ang,
                    'kategori': ang.kategori.get_nama(),
                    'batas': ang.batas,
                    'terpakai': terpakai,
                    'sisa': ang.hitung_sisa(semua_transaksi),
                    'persentase': persen,
                    'melebihi': melebihi,
                })

    chart_data = _build_monthly_chart_data(pengelola, cur_month, cur_year)

    context = {
        'pengguna': pengelola.pengguna,
        'total_saldo': total_saldo,
        'saldo_tunai': saldo_tunai,
        'saldo_bank': saldo_bank,
        'saldo_ewallet': saldo_ewallet,
        'daftar_akun': pengelola.daftar_akun,
        'transaksi_terbaru': transaksi_terbaru,
        'anggaran_list': anggaran_list,
        'bulan_nama': f"{NAMA_BULAN_ID[cur_month]} {cur_year}",
        'chart_data': chart_data,
    }
    return render(request, 'dompetku/dashboard.html', context)


# ==========================================
# 3. KELOLA AKUN
# ==========================================

@pin_required
def akun_list_view(request):
    storage = get_storage()
    pengelola = storage.muat()

    # Dapatkan ringkasan jumlah transaksi per akun
    daftar_info_akun = []
    for a in pengelola.daftar_akun:
        daftar_info_akun.append({
            'akun': a,
            'jumlah_transaksi': len(a.daftar_transaksi)
        })

    context = {
        'daftar_info_akun': daftar_info_akun,
        'total_saldo': pengelola.total_saldo(),
        'jenis_akun_choices': [j.value for j in JenisAkun]
    }
    return render(request, 'dompetku/akun/index.html', context)


@pin_required
def akun_tambah_view(request):
    if request.method == 'POST':
        nama_akun = request.POST.get('nama_akun', '').strip()
        jenis_str = request.POST.get('jenis', '').strip()
        saldo_awal_str = request.POST.get('saldo_awal', '0').strip()

        try:
            saldo_awal = float(saldo_awal_str) if saldo_awal_str else 0.0
            if saldo_awal < 0:
                messages.error(request, "Saldo awal tidak boleh negatif.")
                return redirect('dompetku:akun_list')

            jenis = JenisAkun(jenis_str)
            storage = get_storage()
            pengelola = storage.muat()

            akun_baru = Akun(nama_akun=nama_akun, jenis=jenis, saldo_awal=saldo_awal)
            pengelola.tambah_akun(akun_baru)
            storage.simpan(pengelola)

            messages.success(request, f"Akun '{nama_akun}' berhasil ditambahkan dengan saldo Rp {saldo_awal:,.2f}.")
        except Exception as e:
            messages.error(request, f"Gagal menambahkan akun: {str(e)}")

    return redirect('dompetku:akun_list')


@pin_required
def akun_ubah_view(request, id_akun):
    storage = get_storage()
    pengelola = storage.muat()
    akun = pengelola.get_akun(id_akun)

    if not akun:
        messages.error(request, "Akun tidak ditemukan.")
        return redirect('dompetku:akun_list')

    if request.method == 'POST':
        nama_akun = request.POST.get('nama_akun', '').strip()
        jenis_str = request.POST.get('jenis', '').strip()
        saldo_str = request.POST.get('saldo', '').strip()

        try:
            jenis = JenisAkun(jenis_str) if jenis_str else None
            saldo_baru = float(saldo_str) if saldo_str != '' else None
            if saldo_baru is not None and saldo_baru < 0:
                messages.error(request, "Saldo tidak boleh bernilai negatif.")
                return redirect('dompetku:akun_list')

            pengelola.ubah_akun(id_akun, nama_akun, jenis, saldo_baru)
            storage.simpan(pengelola)
            messages.success(request, f"Akun '{nama_akun}' berhasil diperbarui.")
        except Exception as e:
            messages.error(request, f"Gagal memperbarui akun: {str(e)}")

    return redirect('dompetku:akun_list')


@pin_required
def akun_hapus_view(request, id_akun):
    storage = get_storage()
    pengelola = storage.muat()
    akun = pengelola.get_akun(id_akun)

    if not akun:
        messages.error(request, "Akun tidak ditemukan.")
        return redirect('dompetku:akun_list')

    if request.method == 'POST':
        nama = akun.nama_akun
        pengelola.hapus_akun(id_akun)
        storage.simpan(pengelola)
        messages.success(request, f"Akun '{nama}' beserta transaksinya berhasil dihapus.")

    return redirect('dompetku:akun_list')


# ==========================================
# 4. KELOLA KATEGORI
# ==========================================

@pin_required
def kategori_list_view(request):
    storage = get_storage()
    pengelola = storage.muat()

    kategori_pemasukan = [k for k in pengelola.daftar_kategori if k.get_jenis() == JenisKategori.PEMASUKAN]
    kategori_pengeluaran = [k for k in pengelola.daftar_kategori if k.get_jenis() == JenisKategori.PENGELUARAN]

    context = {
        'kategori_pemasukan': kategori_pemasukan,
        'kategori_pengeluaran': kategori_pengeluaran,
        'jenis_kategori_choices': [j.value for j in JenisKategori]
    }
    return render(request, 'dompetku/kategori/index.html', context)


@pin_required
def kategori_tambah_view(request):
    if request.method == 'POST':
        nama = request.POST.get('nama', '').strip()
        jenis_str = request.POST.get('jenis', '').strip()

        try:
            jenis = JenisKategori(jenis_str)
            kategori_baru = Kategori(nama=nama, jenis=jenis)
            storage = get_storage()
            pengelola = storage.muat()
            pengelola.tambah_kategori(kategori_baru)
            storage.simpan(pengelola)
            messages.success(request, f"Kategori '{nama}' ({jenis_str}) berhasil ditambahkan.")
        except Exception as e:
            messages.error(request, f"Gagal menambahkan kategori: {str(e)}")

    return redirect('dompetku:kategori_list')


@pin_required
def kategori_ubah_view(request, id_kategori):
    storage = get_storage()
    pengelola = storage.muat()
    kategori = pengelola.get_kategori(id_kategori)

    if not kategori:
        messages.error(request, "Kategori tidak ditemukan.")
        return redirect('dompetku:kategori_list')

    if request.method == 'POST':
        nama = request.POST.get('nama', '').strip()
        try:
            pengelola.ubah_kategori(id_kategori, nama)
            storage.simpan(pengelola)
            messages.success(request, f"Kategori berhasil diubah menjadi '{nama}'.")
        except Exception as e:
            messages.error(request, f"Gagal mengubah kategori: {str(e)}")

    return redirect('dompetku:kategori_list')


@pin_required
def kategori_hapus_view(request, id_kategori):
    storage = get_storage()
    pengelola = storage.muat()
    kategori = pengelola.get_kategori(id_kategori)

    if not kategori:
        messages.error(request, "Kategori tidak ditemukan.")
        return redirect('dompetku:kategori_list')

    if request.method == 'POST':
        nama = kategori.get_nama()
        pengelola.hapus_kategori(id_kategori)
        storage.simpan(pengelola)
        messages.success(request, f"Kategori '{nama}' berhasil dihapus.")

    return redirect('dompetku:kategori_list')


# ==========================================
# 5. PENCATATAN, UBAH, DAN HAPUS TRANSAKSI
# ==========================================

@pin_required
def transaksi_tambah_view(request):
    storage = get_storage()
    pengelola = storage.muat()

    jenis_default = request.GET.get('jenis', 'PENGELUARAN').upper()
    if jenis_default not in ['PEMASUKAN', 'PENGELUARAN']:
        jenis_default = 'PENGELUARAN'

    pesan_peringatan_anggaran = None
    pesan_error_saldo = None

    now = datetime.now()
    kategori_pengeluaran = [k for k in pengelola.daftar_kategori if k.get_jenis() == JenisKategori.PENGELUARAN]
    kategori_anggaran_info = []
    for k in kategori_pengeluaran:
        ang = pengelola.get_anggaran(k, now.month, now.year)
        terpakai = ang.hitung_terpakai(pengelola.get_semua_transaksi()) if ang else 0.0
        batas = ang.batas if ang else 0.0
        kategori_anggaran_info.append({
            'kategori': k,
            'batas': batas,
            'terpakai': terpakai,
            'sisa': batas - terpakai if batas > 0 else 0,
            'ada_anggaran': ang is not None,
            'melebihi': terpakai > batas if ang else False
        })

    if request.method == 'POST':
        jenis = request.POST.get('jenis', 'PENGELUARAN').upper()
        nominal_str = request.POST.get('nominal', '0').strip()
        tanggal_str = request.POST.get('tanggal', '').strip()
        id_kategori = request.POST.get('kategori', '').strip()
        id_akun = request.POST.get('akun', '').strip()
        keterangan = request.POST.get('keterangan', '').strip()

        try:
            nominal = float(nominal_str)
            if nominal <= 0:
                raise ValueError("Nominal transaksi harus lebih dari nol.")

            tanggal = datetime.strptime(tanggal_str, "%Y-%m-%d").date() if tanggal_str else date.today()
            akun = pengelola.get_akun(id_akun)
            kategori = pengelola.get_kategori(id_kategori)

            if not akun:
                raise ValueError("Akun yang dipilih tidak valid.")
            if not kategori:
                raise ValueError("Kategori yang dipilih tidak valid.")

            # Buat objek domain polimorfik
            if jenis == 'PEMASUKAN':
                transaksi = Pemasukan(
                    nominal=nominal,
                    tanggal=tanggal,
                    keterangan=keterangan,
                    kategori=kategori,
                    akun=akun
                )
            else:
                transaksi = Pengeluaran(
                    nominal=nominal,
                    tanggal=tanggal,
                    keterangan=keterangan,
                    kategori=kategori,
                    akun=akun
                )

            # Catat transaksi lewat domain PengelolaKeuangan (Polymorphic dispatch)
            sukses = pengelola.catat_transaksi(transaksi)

            if not sukses:
                # Saldo tidak cukup (KF-08, UC-12)
                pesan_error_saldo = f"Transaksi ditolak: Saldo pada akun '{akun.nama_akun}' (Rp {akun.saldo:,.2f}) tidak mencukupi untuk pengeluaran sebesar Rp {nominal:,.2f}."
                messages.error(request, pesan_error_saldo)
            else:
                # Simpan perubahan ke database
                storage.simpan(pengelola)

                # Periksa apakah pengeluaran melampaui anggaran kategori (KF-12, UC-13)
                if jenis == 'PENGELUARAN':
                    melebihi, terpakai, batas = pengelola.periksa_anggaran(kategori, tanggal.month, tanggal.year)
                    if melebihi:
                        pesan_peringatan_anggaran = (
                            f"Peringatan: Anggaran kategori '{kategori.get_nama()}' terlampaui! "
                            f"(Total terpakai: Rp {terpakai:,.2f} dari batas Rp {batas:,.2f})"
                        )
                        messages.warning(request, pesan_peringatan_anggaran)
                    else:
                        messages.success(request, f"Pengeluaran sebesar Rp {nominal:,.2f} berhasil dicatat pada akun '{akun.nama_akun}'.")
                else:
                    messages.success(request, f"Pemasukan sebesar Rp {nominal:,.2f} berhasil dicatat pada akun '{akun.nama_akun}'.")

                return redirect('dompetku:transaksi_riwayat')

        except Exception as e:
            messages.error(request, f"Gagal mencatat transaksi: {str(e)}")

    context = {
        'jenis_default': jenis_default,
        'daftar_akun': pengelola.daftar_akun,
        'kategori_pemasukan': [k for k in pengelola.daftar_kategori if k.get_jenis() == JenisKategori.PEMASUKAN],
        'kategori_pengeluaran': kategori_pengeluaran,
        'kategori_anggaran_info': kategori_anggaran_info,
        'tanggal_hari_ini': date.today().strftime("%Y-%m-%d"),
        'pesan_peringatan_anggaran': pesan_peringatan_anggaran,
        'pesan_error_saldo': pesan_error_saldo,
    }
    return render(request, 'dompetku/transaksi/form.html', context)


@pin_required
def transaksi_riwayat_view(request):
    storage = get_storage()
    pengelola = storage.muat()

    # Parameter filter & pencarian (KF-14)
    akun_id = request.GET.get('akun', '').strip() or None
    kategori_id = request.GET.get('kategori', '').strip() or None
    tgl_mulai_str = request.GET.get('tgl_mulai', '').strip()
    tgl_akhir_str = request.GET.get('tgl_akhir', '').strip()
    keyword = request.GET.get('q', '').strip() or None

    tgl_mulai = None
    tgl_akhir = None
    if tgl_mulai_str:
        try:
            tgl_mulai = datetime.strptime(tgl_mulai_str, "%Y-%m-%d").date()
        except ValueError:
            pass
    if tgl_akhir_str:
        try:
            tgl_akhir = datetime.strptime(tgl_akhir_str, "%Y-%m-%d").date()
        except ValueError:
            pass

    daftar_transaksi = pengelola.filter_transaksi(
        akun_id=akun_id,
        kategori_id=kategori_id,
        tgl_mulai=tgl_mulai,
        tgl_akhir=tgl_akhir,
        keyword=keyword
    )

    total_nominal_pemasukan = sum(t.nominal for t in daftar_transaksi if t.get_jenis() == "PEMASUKAN")
    total_nominal_pengeluaran = sum(t.nominal for t in daftar_transaksi if t.get_jenis() == "PENGELUARAN")

    context = {
        'daftar_transaksi': daftar_transaksi,
        'daftar_akun': pengelola.daftar_akun,
        'daftar_kategori': pengelola.daftar_kategori,
        'selected_akun': akun_id,
        'selected_kategori': kategori_id,
        'tgl_mulai': tgl_mulai_str,
        'tgl_akhir': tgl_akhir_str,
        'keyword': keyword or '',
        'total_pemasukan': total_nominal_pemasukan,
        'total_pengeluaran': total_nominal_pengeluaran,
    }
    return render(request, 'dompetku/transaksi/riwayat.html', context)


@pin_required
def transaksi_ubah_view(request, id_transaksi):
    storage = get_storage()
    pengelola = storage.muat()
    transaksi = pengelola.get_transaksi(id_transaksi)

    if not transaksi:
        messages.error(request, "Transaksi tidak ditemukan.")
        return redirect('dompetku:transaksi_riwayat')

    if request.method == 'POST':
        nominal_str = request.POST.get('nominal', '0').strip()
        tanggal_str = request.POST.get('tanggal', '').strip()
        id_kategori = request.POST.get('kategori', '').strip()
        id_akun = request.POST.get('akun', '').strip()
        keterangan = request.POST.get('keterangan', '').strip()

        try:
            nominal = float(nominal_str)
            if nominal <= 0:
                raise ValueError("Nominal harus lebih dari nol.")
            tanggal = datetime.strptime(tanggal_str, "%Y-%m-%d").date()
            akun = pengelola.get_akun(id_akun)
            kategori = pengelola.get_kategori(id_kategori)

            if not akun or not kategori:
                raise ValueError("Akun atau kategori tidak valid.")

            berhasil = pengelola.ubah_transaksi(
                id_transaksi=id_transaksi,
                nominal_baru=nominal,
                keterangan_baru=keterangan,
                tanggal_baru=tanggal,
                kategori_baru=kategori,
                akun_baru=akun
            )

            if not berhasil:
                messages.error(request, "Perubahan ditolak: Saldo akun tidak mencukupi untuk menyesuaikan transaksi ini.")
            else:
                storage.simpan(pengelola)
                messages.success(request, "Transaksi berhasil diperbarui dan saldo disesuaikan.")
                return redirect('dompetku:transaksi_riwayat')

        except Exception as e:
            messages.error(request, f"Gagal mengubah transaksi: {str(e)}")

    context = {
        'transaksi': transaksi,
        'daftar_akun': pengelola.daftar_akun,
        'daftar_kategori': [k for k in pengelola.daftar_kategori if k.get_jenis().value == transaksi.get_jenis()],
    }
    return render(request, 'dompetku/transaksi/ubah.html', context)


@pin_required
def transaksi_hapus_view(request, id_transaksi):
    storage = get_storage()
    pengelola = storage.muat()

    if request.method == 'POST':
        try:
            berhasil = pengelola.hapus_transaksi(id_transaksi)
            if berhasil:
                storage.simpan(pengelola)
                messages.success(request, "Transaksi berhasil dihapus dan saldo akun telah dikembalikan.")
            else:
                messages.error(request, "Transaksi tidak ditemukan atau gagal dibatalkan.")
        except Exception as e:
            messages.error(request, f"Gagal menghapus transaksi: {str(e)}")

    return redirect('dompetku:transaksi_riwayat')


# ==========================================
# 6. ANGGARAN
# ==========================================

@pin_required
def anggaran_view(request):
    storage = get_storage()
    pengelola = storage.muat()

    now = datetime.now()
    bulan_str = request.GET.get('bulan', str(now.month))
    tahun_str = request.GET.get('tahun', str(now.year))

    try:
        bulan = int(bulan_str)
        tahun = int(tahun_str)
    except ValueError:
        bulan = now.month
        tahun = now.year

    semua_transaksi = pengelola.get_semua_transaksi()
    kategori_pengeluaran = [k for k in pengelola.daftar_kategori if k.get_jenis() == JenisKategori.PENGELUARAN]

    daftar_status_anggaran = []
    for ang in pengelola.daftar_anggaran:
        if ang.bulan == bulan and ang.tahun == tahun:
            terpakai = ang.hitung_terpakai(semua_transaksi)
            sisa = ang.hitung_sisa(semua_transaksi)
            persen = ang.persentase_terpakai(semua_transaksi)
            melebihi = ang.is_melebihi(semua_transaksi)
            daftar_status_anggaran.append({
                'anggaran': ang,
                'kategori': ang.kategori,
                'batas': ang.batas,
                'terpakai': terpakai,
                'sisa': sisa,
                'persentase': persen,
                'melebihi': melebihi,
            })

    context = {
        'bulan': bulan,
        'tahun': tahun,
        'daftar_status_anggaran': daftar_status_anggaran,
        'kategori_pengeluaran': kategori_pengeluaran,
        'daftar_bulan': [
            (1, 'Januari'), (2, 'Februari'), (3, 'Maret'), (4, 'April'),
            (5, 'Mei'), (6, 'Juni'), (7, 'Juli'), (8, 'Agustus'),
            (9, 'September'), (10, 'Oktober'), (11, 'November'), (12, 'Desember')
        ],
        'daftar_tahun': [2024, 2025, 2026, 2027],
    }
    return render(request, 'dompetku/anggaran/index.html', context)


@pin_required
def anggaran_atur_view(request):
    if request.method == 'POST':
        id_kategori = request.POST.get('kategori', '').strip()
        batas_str = request.POST.get('batas', '0').strip()
        bulan_str = request.POST.get('bulan', '').strip()
        tahun_str = request.POST.get('tahun', '').strip()

        try:
            batas = float(batas_str)
            bulan = int(bulan_str)
            tahun = int(tahun_str)

            storage = get_storage()
            pengelola = storage.muat()
            kategori = pengelola.get_kategori(id_kategori)

            if not kategori:
                messages.error(request, "Kategori tidak ditemukan.")
                return redirect(f'/anggaran/?bulan={bulan}&tahun={tahun}')

            pengelola.atur_anggaran(kategori, batas, bulan, tahun)
            storage.simpan(pengelola)
            messages.success(request, f"Batas anggaran untuk '{kategori.get_nama()}' berhasil disimpan (Rp {batas:,.2f}).")
            return redirect(f'/anggaran/?bulan={bulan}&tahun={tahun}')

        except Exception as e:
            messages.error(request, f"Gagal menetapkan anggaran: {str(e)}")

    return redirect('dompetku:anggaran')


@pin_required
def anggaran_hapus_view(request, id_anggaran):
    storage = get_storage()
    pengelola = storage.muat()

    bulan = request.POST.get('bulan', '')
    tahun = request.POST.get('tahun', '')

    if request.method == 'POST':
        pengelola.hapus_anggaran(id_anggaran)
        storage.simpan(pengelola)
        messages.success(request, "Batas anggaran berhasil dihapus.")

    return redirect(f'/anggaran/?bulan={bulan}&tahun={tahun}')


# ==========================================
# 7. LAPORAN & EKSPOR CSV
# ==========================================

@pin_required
def laporan_view(request):
    storage = get_storage()
    pengelola = storage.muat()

    now = datetime.now()
    bulan_str = request.GET.get('bulan', str(now.month))
    tahun_str = request.GET.get('tahun', str(now.year))

    try:
        bulan = int(bulan_str)
        tahun = int(tahun_str)
    except ValueError:
        bulan = now.month
        tahun = now.year

    if bulan < 1 or bulan > 12:
        bulan = now.month

    laporan = pengelola.buat_laporan(bulan, tahun)
    total_pemasukan = laporan.hitung_total_pemasukan()
    total_pengeluaran = laporan.hitung_total_pengeluaran()
    selisih = laporan.hitung_selisih()
    ringkasan_kategori = laporan.ringkasan_per_kategori()
    chart_data = _build_monthly_chart_data(pengelola, bulan, tahun)

    context = {
        'bulan': bulan,
        'tahun': tahun,
        'nama_bulan': NAMA_BULAN_ID[bulan],
        'total_pemasukan': total_pemasukan,
        'total_pengeluaran': total_pengeluaran,
        'selisih': selisih,
        'ringkasan_kategori': ringkasan_kategori.values(),
        'daftar_transaksi': laporan.daftar_transaksi,
        'daftar_bulan': DAFTAR_BULAN_CHOICES,
        'daftar_tahun': [2024, 2025, 2026, 2027],
        'chart_data': chart_data,
    }
    return render(request, 'dompetku/laporan/index.html', context)


@pin_required
def laporan_ekspor_csv_view(request):
    storage = get_storage()
    pengelola = storage.muat()

    now = datetime.now()
    bulan = int(request.GET.get('bulan', now.month))
    tahun = int(request.GET.get('tahun', now.year))

    laporan = pengelola.buat_laporan(bulan, tahun)

    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = f'attachment; filename="Laporan_DompetKu_{bulan:02d}_{tahun}.csv"'

    laporan.ekspor_csv(response)
    return response
