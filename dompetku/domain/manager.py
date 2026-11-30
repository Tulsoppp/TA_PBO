from datetime import date
from typing import Optional, List, Tuple
from .pengguna import Pengguna
from .akun import Akun
from .kategori import Kategori
from .transaksi import Transaksi, Pemasukan, Pengeluaran
from .anggaran import Anggaran
from .laporan import Laporan
from .enums import JenisAkun, JenisKategori

class PengelolaKeuangan:
    """
    Class PengelolaKeuangan sebagai pusat pengelolaan data dan alur aplikasi DompetKu.
    Menyimpan komposisi Pengguna, Akun, Kategori, dan Anggaran.
    Mengatur proses pencatatan transaksi dengan polymorphism, verifikasi saldo, dan peringatan anggaran.
    """
    def __init__(self, pengguna: Optional[Pengguna] = None):
        self.__pengguna = pengguna
        self.__daftar_akun: List[Akun] = []
        self.__daftar_kategori: List[Kategori] = []
        self.__daftar_anggaran: List[Anggaran] = []

    @property
    def pengguna(self) -> Optional[Pengguna]:
        return self.__pengguna

    @pengguna.setter
    def pengguna(self, p: Pengguna) -> None:
        self.__pengguna = p

    @property
    def daftar_akun(self) -> List[Akun]:
        return list(self.__daftar_akun)

    @property
    def daftar_kategori(self) -> List[Kategori]:
        return list(self.__daftar_kategori)

    @property
    def daftar_anggaran(self) -> List[Anggaran]:
        return list(self.__daftar_anggaran)

    def tambah_anggaran(self, anggaran: Anggaran) -> None:
        self.__daftar_anggaran.append(anggaran)

    # --- Manajemen Akun ---
    def tambah_akun(self, akun: Akun) -> None:
        self.__daftar_akun.append(akun)

    def get_akun(self, id_akun: str) -> Optional[Akun]:
        for a in self.__daftar_akun:
            if a.id_akun == id_akun:
                return a
        return None

    def ubah_akun(
        self,
        id_akun: str,
        nama_baru: str,
        jenis_baru: Optional[JenisAkun] = None,
        saldo_baru: Optional[float] = None
    ) -> bool:
        akun = self.get_akun(id_akun)
        if not akun:
            return False
        akun.nama_akun = nama_baru
        if jenis_baru:
            akun.jenis = jenis_baru
        if saldo_baru is not None:
            akun.atur_saldo(saldo_baru)
        return True

    def hapus_akun(self, id_akun: str) -> bool:
        for i, a in enumerate(self.__daftar_akun):
            if a.id_akun == id_akun:
                self.__daftar_akun.pop(i)
                return True
        return False

    def total_saldo(self) -> float:
        return sum(a.saldo for a in self.__daftar_akun)

    # --- Manajemen Kategori ---
    def tambah_kategori(self, kategori: Kategori) -> None:
        self.__daftar_kategori.append(kategori)

    def get_kategori(self, id_kategori: str) -> Optional[Kategori]:
        for k in self.__daftar_kategori:
            if k.id_kategori == id_kategori:
                return k
        return None

    def ubah_kategori(self, id_kategori: str, nama_baru: str) -> bool:
        kategori = self.get_kategori(id_kategori)
        if not kategori:
            return False
        kategori.set_nama(nama_baru)
        return True

    def hapus_kategori(self, id_kategori: str) -> bool:
        for i, k in enumerate(self.__daftar_kategori):
            if k.id_kategori == id_kategori:
                self.__daftar_kategori.pop(i)
                return True
        return False

    # --- Manajemen Transaksi (Polymorphism) ---
    def get_semua_transaksi(self) -> List[Transaksi]:
        semua = []
        for akun in self.__daftar_akun:
            semua.extend(akun.daftar_transaksi)
        return sorted(semua, key=lambda t: t.tanggal, reverse=True)

    def get_transaksi(self, id_transaksi: str) -> Optional[Transaksi]:
        for akun in self.__daftar_akun:
            for t in akun.daftar_transaksi:
                if t.id_transaksi == id_transaksi:
                    return t
        return None

    def catat_transaksi(self, t: Transaksi) -> bool:
        """
        Mencatat transaksi menggunakan Dynamic Dispatch (Polymorphism).
        Memanggil t.proses_transaksi() yang perilakunya berbeda antara Pemasukan dan Pengeluaran.
        """
        if not t.proses_transaksi():
            return False
        t.akun.tambah_transaksi(t)
        return True

    def ubah_transaksi(
        self,
        id_transaksi: str,
        nominal_baru: float,
        keterangan_baru: str,
        tanggal_baru: date,
        kategori_baru: Kategori,
        akun_baru: Akun
    ) -> bool:
        transaksi_lama = self.get_transaksi(id_transaksi)
        if not transaksi_lama:
            return False

        akun_lama = transaksi_lama.akun

        # Kembalikan saldo dari transaksi lama
        transaksi_lama.batalkan()

        # Buat transaksi baru dengan jenis yang sama
        if transaksi_lama.get_jenis() == "PEMASUKAN":
            transaksi_baru = Pemasukan(
                nominal=nominal_baru,
                tanggal=tanggal_baru,
                keterangan=keterangan_baru,
                kategori=kategori_baru,
                akun=akun_baru,
                id_transaksi=id_transaksi
            )
        else:
            transaksi_baru = Pengeluaran(
                nominal=nominal_baru,
                tanggal=tanggal_baru,
                keterangan=keterangan_baru,
                kategori=kategori_baru,
                akun=akun_baru,
                id_transaksi=id_transaksi
            )

        # Coba proses transaksi baru
        if not transaksi_baru.proses_transaksi():
            # Rollback: bila gagal (misal saldo tidak cukup), kembalikan transaksi lama
            transaksi_lama.proses_transaksi()
            return False

        # Perbarui relasi transaksi di akun
        akun_lama.hapus_transaksi(id_transaksi)
        akun_baru.tambah_transaksi(transaksi_baru)
        return True

    def hapus_transaksi(self, id_transaksi: str) -> bool:
        transaksi = self.get_transaksi(id_transaksi)
        if not transaksi:
            return False
        transaksi.batalkan()
        transaksi.akun.hapus_transaksi(id_transaksi)
        return True

    def filter_transaksi(
        self,
        akun_id: Optional[str] = None,
        kategori_id: Optional[str] = None,
        tgl_mulai: Optional[date] = None,
        tgl_akhir: Optional[date] = None,
        keyword: Optional[str] = None
    ) -> List[Transaksi]:
        hasil = self.get_semua_transaksi()
        if akun_id:
            hasil = [t for t in hasil if t.akun.id_akun == akun_id]
        if kategori_id:
            hasil = [t for t in hasil if t.kategori.id_kategori == kategori_id]
        if tgl_mulai:
            hasil = [t for t in hasil if t.tanggal >= tgl_mulai]
        if tgl_akhir:
            hasil = [t for t in hasil if t.tanggal <= tgl_akhir]
        if keyword:
            kw = keyword.lower()
            hasil = [
                t for t in hasil
                if kw in t.keterangan.lower() or kw in t.kategori.get_nama().lower() or kw in t.akun.nama_akun.lower()
            ]
        return hasil

    # --- Manajemen Anggaran ---
    def atur_anggaran(self, kategori: Kategori, batas: float, bulan: int, tahun: int) -> Anggaran:
        for ang in self.__daftar_anggaran:
            if (
                ang.kategori.id_kategori == kategori.id_kategori and
                ang.bulan == bulan and
                ang.tahun == tahun
            ):
                ang.set_batas(batas)
                return ang
        baru = Anggaran(kategori, batas, bulan, tahun)
        self.__daftar_anggaran.append(baru)
        return baru

    def get_anggaran(self, kategori, bulan: int, tahun: int) -> Optional[Anggaran]:
        kat_id = kategori if isinstance(kategori, str) else kategori.id_kategori
        for ang in self.__daftar_anggaran:
            if (
                ang.kategori.id_kategori == kat_id and
                ang.bulan == bulan and
                ang.tahun == tahun
            ):
                return ang
        return None

    def get_anggaran_terlampaui(self, bulan: int, tahun: int) -> List[dict]:
        semua_transaksi = self.get_semua_transaksi()
        hasil = []
        for ang in self.__daftar_anggaran:
            if ang.bulan == bulan and ang.tahun == tahun:
                if ang.is_melebihi(semua_transaksi):
                    terpakai = ang.hitung_terpakai(semua_transaksi)
                    hasil.append({
                        'anggaran': ang,
                        'kategori': ang.kategori.get_nama(),
                        'id_kategori': ang.kategori.id_kategori,
                        'batas': ang.batas,
                        'terpakai': terpakai,
                        'lebih': terpakai - ang.batas,
                        'persentase': ang.persentase_terpakai(semua_transaksi)
                    })
        return hasil

    def hapus_anggaran(self, id_anggaran: str) -> bool:
        for i, ang in enumerate(self.__daftar_anggaran):
            if ang.id_anggaran == id_anggaran:
                self.__daftar_anggaran.pop(i)
                return True
        return False

    def periksa_anggaran(self, kategori: Kategori, bulan: int, tahun: int) -> Tuple[bool, float, float]:
        """
        Memeriksa apakah pengeluaran kategori melampaui anggarannya.
        Mengembalikan tuple: (apakah_melebihi, nominal_terpakai, batas_anggaran).
        """
        ang = self.get_anggaran(kategori, bulan, tahun)
        if not ang:
            return (False, 0.0, 0.0)
        terpakai = ang.hitung_terpakai(self.get_semua_transaksi())
        return (terpakai > ang.batas, terpakai, ang.batas)

    # --- Pembuatan Laporan ---
    def buat_laporan(self, bulan: int, tahun: int) -> Laporan:
        """
        Membuat objek Laporan untuk periode bulan dan tahun yang ditentukan.
        """
        return Laporan(bulan, tahun, self.get_semua_transaksi())

