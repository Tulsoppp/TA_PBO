from datetime import datetime
from .domain.storage import PenyimpananData

def notifikasi_processor(request):
    """
    Context processor untuk menyediakan notifikasi peringatan batas anggaran ke seluruh template.
    """
    if not request.session.get('pin_authenticated', False):
        return {
            'notifikasi_anggaran': [],
            'jumlah_notifikasi': 0,
        }

    try:
        storage = PenyimpananData()
        pengelola = storage.muat()
        now = datetime.now()

        terlampaui = pengelola.get_anggaran_terlampaui(now.month, now.year)

        if not terlampaui and pengelola.daftar_anggaran:
            # Periksa semua anggaran aktif jika bulan berjalan tidak ada yang melebihi
            for ang in pengelola.daftar_anggaran:
                t = pengelola.get_anggaran_terlampaui(ang.bulan, ang.tahun)
                if t:
                    terlampaui.extend(t)
            unique_terlampaui = []
            seen_ids = set()
            for item in terlampaui:
                uid = f"{item['id_kategori']}_{item['anggaran'].bulan}_{item['anggaran'].tahun}"
                if uid not in seen_ids:
                    seen_ids.add(uid)
                    unique_terlampaui.append(item)
            terlampaui = unique_terlampaui

        return {
            'notifikasi_anggaran': terlampaui,
            'jumlah_notifikasi': len(terlampaui),
        }
    except Exception:
        return {
            'notifikasi_anggaran': [],
            'jumlah_notifikasi': 0,
        }
