import csv
from typing import List, Dict, Any, TextIO
from .transaksi import Transaksi

class Laporan:
    """
    Class Laporan merepresentasikan ringkasan transaksi keuangan untuk suatu bulan dan tahun tertentu.
    Menghitung total pemasukan, total pengeluaran, selisih (arus kas bersih),
    dan ringkasan rincian per kategori beserta persentasenya.
    Menyediakan ekspor laporan ke format CSV.
    """
    def __init__(self, bulan: int, tahun: int, daftar_transaksi: List[Transaksi]):
        self.__bulan = int(bulan)
        self.__tahun = int(tahun)
        # Saring transaksi yang sesuai dengan periode laporan
        self.__daftar_transaksi = [
            t for t in daftar_transaksi
            if t.tanggal.month == self.__bulan and t.tanggal.year == self.__tahun
        ]

    @property
    def bulan(self) -> int:
        return self.__bulan

    @property
    def tahun(self) -> int:
        return self.__tahun

    @property
    def daftar_transaksi(self) -> List[Transaksi]:
        return list(self.__daftar_transaksi)

    def hitung_total_pemasukan(self) -> float:
        return sum(t.nominal for t in self.__daftar_transaksi if t.get_jenis() == "PEMASUKAN")

    def hitung_total_pengeluaran(self) -> float:
        return sum(t.nominal for t in self.__daftar_transaksi if t.get_jenis() == "PENGELUARAN")

    def hitung_selisih(self) -> float:
        return self.hitung_total_pemasukan() - self.hitung_total_pengeluaran()

    def ringkasan_per_kategori(self) -> Dict[str, Dict[str, Any]]:
        """
        Menghasilkan dictionary ringkasan pengeluaran dan pemasukan per kategori.
        Contoh:
        {
           'kat_id': {
               'nama': 'Makan',
               'jenis': 'PENGELUARAN',
               'total': 800000.0,
               'persentase': 64.0
           }
        }
        """
        total_pemasukan = self.hitung_total_pemasukan()
        total_pengeluaran = self.hitung_total_pengeluaran()
        ringkasan: Dict[str, Dict[str, Any]] = {}

        for t in self.__daftar_transaksi:
            kat_id = t.kategori.id_kategori
            kat_nama = t.kategori.get_nama()
            jenis = t.get_jenis()

            if kat_id not in ringkasan:
                ringkasan[kat_id] = {
                    "id": kat_id,
                    "nama": kat_nama,
                    "jenis": jenis,
                    "total": 0.0,
                    "persentase": 0.0
                }
            ringkasan[kat_id]["total"] += t.nominal

        for kat_id, data in ringkasan.items():
            base = total_pemasukan if data["jenis"] == "PEMASUKAN" else total_pengeluaran
            if base > 0:
                data["persentase"] = round((data["total"] / base) * 100, 1)
            else:
                data["persentase"] = 0.0

        # Sort by total descending
        sorted_ringkasan = dict(sorted(ringkasan.items(), key=lambda item: item[1]["total"], reverse=True))
        return sorted_ringkasan

    def ekspor_csv(self, file_output: TextIO) -> None:
        """
        Mengekspor data laporan ke berkas CSV sesuai KF-16.
        """
        writer = csv.writer(file_output)
        writer.writerow(["LAPORAN KEUANGAN BULANAN - DOMPETKU"])
        writer.writerow(["Periode", f"{self.__bulan:02d}-{self.__tahun}"])
        writer.writerow([])
        writer.writerow(["=== RINGKASAN TOTAL ==="])
        writer.writerow(["Total Pemasukan", f"Rp {self.hitung_total_pemasukan():,.2f}"])
        writer.writerow(["Total Pengeluaran", f"Rp {self.hitung_total_pengeluaran():,.2f}"])
        writer.writerow(["Selisih (Arus Kas Bersih)", f"Rp {self.hitung_selisih():,.2f}"])
        writer.writerow([])
        writer.writerow(["=== RINGKASAN PER KATEGORI ==="])
        writer.writerow(["Kategori", "Jenis", "Total (Rp)", "Persentase (%)"])
        for data in self.ringkasan_per_kategori().values():
            writer.writerow([data["nama"], data["jenis"], f"Rp {data['total']:,.2f}", f"{data['persentase']}%"])
        writer.writerow([])
        writer.writerow(["=== RINCIAN RIWAYAT TRANSAKSI ==="])
        writer.writerow(["ID", "Tanggal", "Akun", "Kategori", "Jenis", "Keterangan", "Nominal (Rp)"])
        for t in sorted(self.__daftar_transaksi, key=lambda x: x.tanggal):
            writer.writerow([
                t.id_transaksi,
                t.tanggal.strftime("%Y-%m-%d"),
                t.akun.nama_akun,
                t.kategori.get_nama(),
                t.get_jenis(),
                t.keterangan,
                f"Rp {t.nominal:,.2f}"
            ])

