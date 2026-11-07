from uuid import uuid4
from typing import Optional
from .enums import JenisKategori

class Kategori:
    """
    Class Kategori merepresentasikan pengelompok transaksi (misal Makan, Transport, Gaji).
    Menerapkan Encapsulation dengan getter dan setter.
    """
    def __init__(self, nama: str, jenis: JenisKategori, id_kategori: Optional[str] = None):
        if not nama or not nama.strip():
            raise ValueError("Nama kategori tidak boleh kosong")
        self.__id_kategori = id_kategori or uuid4().hex
        self.__nama = nama.strip()
        if isinstance(jenis, str):
            jenis = JenisKategori(jenis)
        self.__jenis = jenis

    @property
    def id_kategori(self) -> str:
        return self.__id_kategori

    def get_nama(self) -> str:
        return self.__nama

    def set_nama(self, nama: str) -> None:
        if not nama or not nama.strip():
            raise ValueError("Nama kategori tidak boleh kosong")
        self.__nama = nama.strip()

    def get_jenis(self) -> JenisKategori:
        return self.__jenis

    # Property alias untuk kemudahan akses di template Python
    @property
    def nama(self) -> str:
        return self.get_nama()

    @property
    def jenis(self) -> JenisKategori:
        return self.get_jenis()

    def __repr__(self) -> str:
        return f"<Kategori {self.__nama} ({self.__jenis.value})>"

