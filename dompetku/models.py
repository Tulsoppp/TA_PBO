from django.db import models

class PenggunaModel(models.Model):
    id_pengguna = models.CharField(max_length=64, primary_key=True)
    nama = models.CharField(max_length=100)
    pin = models.CharField(max_length=128)
    percobaan_gagal = models.IntegerField(default=0)
    terkunci_hingga = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'pengguna'
        verbose_name = 'Pengguna'
        verbose_name_plural = 'Pengguna'

    def __str__(self):
        return self.nama


class KategoriModel(models.Model):
    id_kategori = models.CharField(max_length=64, primary_key=True)
    nama = models.CharField(max_length=100)
    jenis = models.CharField(max_length=20)  # 'PEMASUKAN' atau 'PENGELUARAN'

    class Meta:
        db_table = 'kategori'
        verbose_name = 'Kategori'
        verbose_name_plural = 'Daftar Kategori'

    def __str__(self):
        return f"{self.nama} ({self.jenis})"


class AkunModel(models.Model):
    id_akun = models.CharField(max_length=64, primary_key=True)
    nama_akun = models.CharField(max_length=100)
    jenis = models.CharField(max_length=20)  # 'TUNAI', 'BANK', 'EWALLET'
    saldo = models.FloatField(default=0.0)

    class Meta:
        db_table = 'akun'
        verbose_name = 'Akun'
        verbose_name_plural = 'Daftar Akun'

    def __str__(self):
        return f"{self.nama_akun} ({self.jenis}): Rp {self.saldo:,.2f}"


class AnggaranModel(models.Model):
    id_anggaran = models.CharField(max_length=64, primary_key=True)
    kategori = models.ForeignKey(KategoriModel, on_delete=models.CASCADE, related_name='anggaran')
    batas = models.FloatField()
    bulan = models.IntegerField()
    tahun = models.IntegerField()

    class Meta:
        db_table = 'anggaran'
        verbose_name = 'Anggaran'
        verbose_name_plural = 'Daftar Anggaran'
        unique_together = ('kategori', 'bulan', 'tahun')

    def __str__(self):
        return f"Anggaran {self.kategori.nama} ({self.bulan}/{self.tahun}): Rp {self.batas:,.2f}"


class TransaksiModel(models.Model):
    id_transaksi = models.CharField(max_length=64, primary_key=True)
    jenis = models.CharField(max_length=20)  # 'PEMASUKAN' atau 'PENGELUARAN'
    nominal = models.FloatField()
    tanggal = models.DateField()
    keterangan = models.CharField(max_length=255, blank=True, default='')
    kategori = models.ForeignKey(KategoriModel, on_delete=models.CASCADE, related_name='transaksi')
    akun = models.ForeignKey(AkunModel, on_delete=models.CASCADE, related_name='transaksi')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'transaksi'
        verbose_name = 'Transaksi'
        verbose_name_plural = 'Daftar Transaksi'
        ordering = ['-tanggal', '-created_at']

    def __str__(self):
        return f"{self.jenis} | {self.tanggal} | Rp {self.nominal:,.2f} | {self.keterangan}"
