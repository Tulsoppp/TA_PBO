from uuid import uuid4
from typing import Optional, List, TYPE_CHECKING
from .kategori import Kategori

if TYPE_CHECKING:
    from .transaksi import Transaksi

class Anggaran:
    """
    Class Anggaran menetapkan batas pengeluaran per kategori per bulan.
    Menghitung realisasi penggunaan dan mendeteksi apakah batas anggaran telah terlampaui.
    """
    def __init__(
        self,
        kategori: Kategori,
        batas: float,
        bulan: int,
        tahun: int,
        id_anggaran: Optional[str] = None
    ):
        if batas <= 0:
            raise ValueError("Batas anggaran harus lebih dari nol")
        if not (1 <= bulan <= 12):
            raise ValueError("Bulan harus di antara 1 dan 12")
        if tahun < 2000:
            raise ValueError("Tahun tidak valid")

        self.__id_anggaran = id_anggaran or uuid4().hex
        self.__kategori = kategori
        self.__batas = float(batas)
        self.__bulan = int(bulan)
        self.__tahun = int(tahun)

    @property
    def id_anggaran(self) -> str:
        return self.__id_anggaran

    @property
    def kategori(self) -> Kategori:
        return self.__kategori

    @property
    def batas(self) -> float:
        return self.__batas

    @property
    def bulan(self) -> int:
        return self.__bulan

    @property
    def tahun(self) -> int:
        return self.__tahun

    def set_batas(self, batas: float) -> None:
        if batas <= 0:
            raise ValueError("Batas anggaran harus lebih dari nol")
        self.__batas = float(batas)

    def hitung_terpakai(self, daftar_transaksi: List['Transaksi']) -> float:
        total = 0.0
        for t in daftar_transaksi:
            if (
                t.get_jenis() == "PENGELUARAN" and
                t.kategori.id_kategori == self.__kategori.id_kategori and
                t.tanggal.month == self.__bulan and
                t.tanggal.year == self.__tahun
            ):
                total += t.nominal
        return total

    def hitung_sisa(self, daftar_transaksi: List['Transaksi']) -> float:
        return self.__batas - self.hitung_terpakai(daftar_transaksi)

    def persentase_terpakai(self, daftar_transaksi: List['Transaksi']) -> float:
        if self.__batas <= 0:
            return 0.0
        return round((self.hitung_terpakai(daftar_transaksi) / self.__batas) * 100, 1)

    def is_melebihi(self, daftar_transaksi: List['Transaksi']) -> bool:
        return self.hitung_terpakai(daftar_transaksi) > self.__batas

    def __repr__(self) -> str:
        return f"<Anggaran {self.__kategori.get_nama()} {self.__bulan}/{self.__tahun}: Rp {self.__batas:,.2f}>"

