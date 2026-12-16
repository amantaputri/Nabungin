"""
Modul AI Nabungin - Prediksi Target Tabungan.

Metode: Regresi Linear Sederhana (Machine Learning, supervised learning).
Model belajar dari riwayat menabung pengguna (hari ke-x  ->  total tabungan y)
dengan rumus  y = a + b*x  (metode kuadrat terkecil / least squares).
Nilai b = kecepatan menabung per hari, dipakai untuk memperkirakan
kapan target tercapai dan apakah sudah sesuai tenggat.
"""
import calendar
import math
from datetime import date, datetime, timedelta

NAMA_BULAN = ["", "Januari", "Februari", "Maret", "April", "Mei", "Juni",
              "Juli", "Agustus", "September", "Oktober", "November", "Desember"]


def tgl_id(d: date) -> str:
    """Format tanggal Indonesia, contoh: 15 Desember 2026."""
    return f"{d.day} {NAMA_BULAN[d.month]} {d.year}"


def regresi_linear(x: list, y: list):
    """Kembalikan (a, b, r2) untuk garis y = a + b*x, atau None jika tidak bisa dihitung."""
    n = len(x)
    if n < 2:
        return None
    mx, my = sum(x) / n, sum(y) / n
    sxx = sum((xi - mx) ** 2 for xi in x)
    if sxx == 0:
        return None
    b = sum((xi - mx) * (yi - my) for xi, yi in zip(x, y)) / sxx
    a = my - b * mx
    ss_tot = sum((yi - my) ** 2 for yi in y)
    ss_res = sum((yi - (a + b * xi)) ** 2 for xi, yi in zip(x, y))
    r2 = 1.0 if ss_tot == 0 else max(0.0, 1 - ss_res / ss_tot)
    return a, b, r2


def bangun_seri(riwayat: list):
    """Ubah riwayat transaksi menjadi deret (hari ke-x, total kumulatif)."""
    per_hari = {}
    for r in riwayat:
        try:
            tgl = datetime.strptime(r["tgl"], "%Y-%m-%d").date()
            per_hari[tgl] = per_hari.get(tgl, 0) + int(r["jumlah"])
        except (KeyError, ValueError, TypeError):
            continue
    if not per_hari:
        return None, [], []
    urut = sorted(per_hari)
    awal = urut[0]
    x, y, total = [], [], 0
    for tgl in urut:
        total += per_hari[tgl]
        x.append((tgl - awal).days)
        y.append(total)
    return awal, x, y


def akhir_bulan(bulan_idx: int, tahun: int):
    """Tenggat = hari terakhir bulan yang dipilih. bulan_idx 0 = tanpa tenggat."""
    if not bulan_idx:
        return None
    return date(tahun, bulan_idx, calendar.monthrange(tahun, bulan_idx)[1])


def prediksi(target: int, saved: int, riwayat: list, bulan_idx: int, tahun: int, hari_ini: date = None) -> dict:
    """Prediksi kapan target tercapai berdasarkan tren menabung."""
    hari_ini = hari_ini or date.today()
    sisa = max(target - saved, 0)
    if sisa == 0:
        return {"status": "tercapai"}

    awal, x, y = bangun_seri(riwayat)
    model = regresi_linear(x, y)
    if model is None:
        return {"status": "data_kurang", "sisa": sisa}

    a, b, r2 = model
    if b <= 0:
        return {"status": "tidak_naik", "sisa": sisa}

    hari_lagi = math.ceil(sisa / b)
    hasil = {
        "status": "ok", "sisa": sisa, "per_hari": b, "per_bulan": b * 30,
        "r2": r2, "hari_lagi": hari_lagi, "estimasi": hari_ini + timedelta(days=hari_lagi),
        "tenggat": akhir_bulan(bulan_idx, tahun), "tepat_waktu": None, "saran_bulanan": None,
    }
    if hasil["tenggat"]:
        hasil["tepat_waktu"] = hasil["estimasi"] <= hasil["tenggat"]
        bulan_sisa = max(1, math.ceil((hasil["tenggat"] - hari_ini).days / 30))
        hasil["saran_bulanan"] = math.ceil(sisa / bulan_sisa)
    return hasil


def _hint(st, teks: str):
    """Tulis satu baris info dengan gaya teks 'ghint' milik Nabungin."""
    st.markdown(f'<p class="ghint">{teks}</p>', unsafe_allow_html=True)


def tampilkan_ai(st, g: dict, rp, bulan_list: list):
    """Tampilkan kartu 'Prediksi AI' pada setiap goals di aplikasi Streamlit."""
    idx = bulan_list.index(g["bulan"]) if g.get("bulan") in bulan_list else 0
    tahun = int(g.get("tahun", 0) or 0)
    h = prediksi(g["target"], g["saved"], g.get("riwayat", []), idx, tahun)

    with st.expander("🤖 Prediksi AI"):
        if h["status"] == "tercapai":
            _hint(st, "Target sudah tercapai, tidak perlu prediksi.")
        elif h["status"] == "data_kurang":
            _hint(st, "AI butuh minimal 2 hari menabung berbeda untuk belajar. Terus isi, ya!")
        elif h["status"] == "tidak_naik":
            _hint(st, "Tren tabungan belum naik. Coba isi lebih rutin agar AI bisa memprediksi.")
        else:
            _hint(st, f'Kecepatan menabung: {rp(int(h["per_bulan"]))} per bulan')
            _hint(st, f'Estimasi tercapai: {tgl_id(h["estimasi"])} (+{h["hari_lagi"]} hari)')
            _hint(st, f'Tingkat keyakinan model (R²): {int(h["r2"] * 100)}%')
            if h["tenggat"] and h["tepat_waktu"]:
                _hint(st, f'Status: ON TRACK sebelum tenggat {tgl_id(h["tenggat"])} ✅')
            elif h["tenggat"]:
                _hint(st, f'Status: TERLAMBAT dari tenggat {tgl_id(h["tenggat"])} ⚠️')
                _hint(st, f'Saran AI: tabung sekitar {rp(h["saran_bulanan"])} per bulan')
