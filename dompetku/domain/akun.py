from uuid import uuid4
from typing import Optional, List, TYPE_CHECKING
from .enums import JenisAkun

if TYPE_CHECKING:
    from .transaksi import Transaksi

class Akun:
    """
    Class Akun merepresentasikan tempat menyimpan saldo dan transaksi (Tunai, Bank, E-Wallet).
    Menerapkan Encapsulation: Saldo tidak dapat diubah langsung dari luar, hanya
    melalui tambah_saldo() dan kurangi_saldo() dengan validasi lengkap.
    """
    def __init__(
        self,
        nama_akun: str,
        jenis: JenisAkun,
        saldo_awal: float = 0.0,
        id_akun: Optional[str] = None
    ):
        if saldo_awal < 0:
            raise ValueError("Saldo awal tidak boleh negatif")
        if not nama_akun or not nama_akun.strip():
            raise ValueError("Nama akun tidak boleh kosong")

        self.__id_akun = id_akun or uuid4().hex
        self.__nama_akun = nama_akun.strip()
        if isinstance(jenis, str):
            jenis = JenisAkun(jenis)
        self.__jenis = jenis
        self.__saldo = float(saldo_awal)
        self.__daftar_transaksi: List['Transaksi'] = []

    @property
    def id_akun(self) -> str:
        return self.__id_akun

    @property
    def nama_akun(self) -> str:
        return self.__nama_akun

    @nama_akun.setter
    def nama_akun(self, nama: str) -> None:
        if not nama or not nama.strip():
            raise ValueError("Nama akun tidak boleh kosong")
        self.__nama_akun = nama.strip()

    @property
    def jenis(self) -> JenisAkun:
        return self.__jenis

    @jenis.setter
    def jenis(self, jenis: JenisAkun) -> None:
        if isinstance(jenis, str):
            jenis = JenisAkun(jenis)
        self.__jenis = jenis

    @property
    def saldo(self) -> float:  # hanya bisa dibaca (getter)
        return self.__saldo

    def get_saldo(self) -> float:
        return self.__saldo

    @property
    def daftar_transaksi(self) -> List['Transaksi']:
        return list(self.__daftar_transaksi)

    def tambah_saldo(self, nominal: float) -> None:
        if nominal <= 0:
            raise ValueError("Nominal harus lebih dari nol")
        self.__saldo += float(nominal)

    def kurangi_saldo(self, nominal: float) -> bool:
        if nominal <= 0:
            raise ValueError("Nominal harus lebih dari nol")
        if nominal > self.__saldo:  # validasi saldo tidak cukup
            return False
        self.__saldo -= float(nominal)
        return True

    def atur_saldo(self, saldo_baru: float) -> None:
        """
        Menyesuaikan saldo ke nilai baru dengan tetap memvalidasi bahwa saldo tidak boleh negatif.
        Menggunakan method tambah_saldo dan kurangi_saldo untuk menjaga enkapsulasi.
        """
        if saldo_baru < 0:
            raise ValueError("Saldo tidak boleh negatif")
        saldo_target = float(saldo_baru)
        selisih = saldo_target - self.__saldo
        if selisih > 0:
            self.tambah_saldo(selisih)
        elif selisih < 0:
            self.kurangi_saldo(abs(selisih))

    def tambah_transaksi(self, t: 'Transaksi') -> None:
        self.__daftar_transaksi.append(t)

    def hapus_transaksi(self, id_transaksi: str) -> bool:
        for i, t in enumerate(self.__daftar_transaksi):
            if t.id_transaksi == id_transaksi:
                self.__daftar_transaksi.pop(i)
                return True
        return False

    def get_riwayat(self) -> List['Transaksi']:
        return sorted(self.__daftar_transaksi, key=lambda t: t.tanggal, reverse=True)

    def __repr__(self) -> str:
        return f"<Akun {self.__nama_akun} ({self.__jenis.value}): Rp {self.__saldo:,.2f}>"

