from uuid import uuid4
import hashlib
from datetime import datetime, timedelta
from typing import Optional

class Pengguna:
    """
    Class Pengguna merepresentasikan pemilik aplikasi dan penyimpan PIN.
    Menerapkan prinsip Encapsulation dengan menyembunyikan atribut sensitif
    seperti PIN (dalam bentuk hash), jumlah percobaan gagal, dan status penguncian.
    """
    MAKS_PERCOBAAN = 3
    DURASI_KUNCI = timedelta(minutes=5)

    def __init__(
        self,
        nama: str,
        pin: str,
        id_pengguna: Optional[str] = None,
        pin_is_hash: bool = False,
        percobaan_gagal: int = 0,
        terkunci_hingga: Optional[datetime] = None
    ):
        self.__id_pengguna = id_pengguna or uuid4().hex
        self.__nama = nama
        self.__pin = pin if pin_is_hash else self.__hash(pin)
        self.__percobaan_gagal = percobaan_gagal
        self.__terkunci_hingga = terkunci_hingga

    @property
    def id_pengguna(self) -> str:
        return self.__id_pengguna

    @property
    def nama(self) -> str:
        return self.__nama

    @nama.setter
    def nama(self, nama: str) -> None:
        if not nama or not nama.strip():
            raise ValueError("Nama tidak boleh kosong")
        self.__nama = nama.strip()

    @property
    def pin_hash(self) -> str:
        return self.__pin

    @property
    def percobaan_gagal(self) -> int:
        return self.__percobaan_gagal

    @property
    def terkunci_hingga(self) -> Optional[datetime]:
        return self.__terkunci_hingga

    @staticmethod
    def __hash(pin: str) -> str:
        return hashlib.sha256(pin.encode()).hexdigest()

    def is_terkunci(self) -> bool:
        if self.__terkunci_hingga:
            now = datetime.now()
            if self.__terkunci_hingga.tzinfo is not None:
                try:
                    from django.utils import timezone
                    now = timezone.now()
                except ImportError:
                    pass
            if now >= self.__terkunci_hingga:
                self.reset_percobaan()  # masa kunci sudah habis
        return self.__terkunci_hingga is not None

    def sisa_waktu_kunci_detik(self) -> int:
        if self.is_terkunci() and self.__terkunci_hingga:
            now = datetime.now()
            if self.__terkunci_hingga.tzinfo is not None:
                try:
                    from django.utils import timezone
                    now = timezone.now()
                except ImportError:
                    pass
            sisa = (self.__terkunci_hingga - now).total_seconds()
            return max(0, int(sisa))
        return 0

    def reset_percobaan(self) -> None:
        self.__percobaan_gagal = 0
        self.__terkunci_hingga = None

    def verifikasi_pin(self, input_pin: str) -> bool:
        if self.is_terkunci():
            return False
        if self.__hash(input_pin) == self.__pin:
            self.reset_percobaan()
            return True
        self.__percobaan_gagal += 1
        if self.__percobaan_gagal >= self.MAKS_PERCOBAAN:
            now = datetime.now()
            try:
                from django.utils import timezone
                now = timezone.now()
            except ImportError:
                pass
            self.__terkunci_hingga = now + self.DURASI_KUNCI
        return False

    def ganti_pin(self, pin_lama: str, pin_baru: str) -> bool:
        if not self.verifikasi_pin(pin_lama):
            return False
        if not pin_baru or len(pin_baru.strip()) < 4:
            raise ValueError("PIN baru minimal harus 4 karakter")
        self.__pin = self.__hash(pin_baru.strip())
        return True
