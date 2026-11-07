from datetime import date
from uuid import uuid4
from abc import ABC, abstractmethod
from typing import Optional
from .kategori import Kategori
from .akun import Akun

class Transaksi(ABC):
    """
    Class abstrak Transaksi sebagai induk dari semua jenis transaksi.
    Menerapkan Inheritance dan Polymorphism dengan mewajibkan implementasi
    method abstrak proses_transaksi(), batalkan(), dan get_jenis().
    """
    def __init__(
        self,
        nominal: float,
        tanggal: date,
        keterangan: str,
        kategori: Kategori,
        akun: Akun,
        id_transaksi: Optional[str] = None
    ):
        if nominal <= 0:
            raise ValueError("Nominal harus lebih dari nol")
        self._id_transaksi = id_transaksi or uuid4().hex
        self._nominal = float(nominal)
        self._tanggal = tanggal
        self._keterangan = (keterangan or "").strip()
        self._kategori = kategori
        self._akun = akun

    @property
    def id_transaksi(self) -> str:
        return self._id_transaksi

    @property
    def nominal(self) -> float:
        return self._nominal

    @property
    def tanggal(self) -> date:
        return self._tanggal

    @property
    def keterangan(self) -> str:
        return self._keterangan

    @property
    def kategori(self) -> Kategori:
        return self._kategori

    @property
    def akun(self) -> Akun:
        return self._akun

    @abstractmethod
    def proses_transaksi(self) -> bool:
        """
        Memproses transaksi dan memperbarui saldo akun.
        Mengembalikan True jika berhasil, False jika ditolak (misal saldo kurang).
        """
        ...

    @abstractmethod
    def batalkan(self) -> None:
        """
        Membatalkan efek transaksi pada saldo akun (misal saat transaksi diubah atau dihapus).
        """
        ...

    @abstractmethod
    def get_jenis(self) -> str:
        """
        Mengembalikan jenis transaksi: 'PEMASUKAN' atau 'PENGELUARAN'.
        """
        ...

    def __repr__(self) -> str:
        return f"<{self.get_jenis()} {self._id_transaksi[:8]} | {self._tanggal} | Rp {self._nominal:,.2f} | {self._keterangan}>"


class Pemasukan(Transaksi):
    """
    Class Pemasukan mewarisi Transaksi.
    Proses transaksi menambah saldo akun.
    """
    def proses_transaksi(self) -> bool:
        self._akun.tambah_saldo(self._nominal)
        return True

    def batalkan(self) -> None:
        if not self._akun.kurangi_saldo(self._nominal):
            raise ValueError("Saldo tidak cukup untuk membatalkan pemasukan")

    def get_jenis(self) -> str:
        return "PEMASUKAN"


class Pengeluaran(Transaksi):
    """
    Class Pengeluaran mewarisi Transaksi.
    Proses transaksi mengurangi saldo akun jika saldo mencukupi.
    """
    def proses_transaksi(self) -> bool:
        return self._akun.kurangi_saldo(self._nominal)

    def batalkan(self) -> None:
        self._akun.tambah_saldo(self._nominal)

    def get_jenis(self) -> str:
        return "PENGELUARAN"

