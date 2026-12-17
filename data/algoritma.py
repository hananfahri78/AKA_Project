"""
algoritma.py  -  Bagian Anggota 1 (Algorithm & Data)
Proyeksi penduduk: P(t) = P0 * (1 + r)^t

Kontrak fungsi (supaya mudah digabung dengan rekursif.py milik Anggota 2):
    fungsi(x, n) -> (hasil, jumlah_perkalian)
"""
import csv


def pangkat_naif(x, n):
    """Naive exponentiation, iteratif. T(n) = n perkalian -> O(n)."""
    hasil, ops = 1.0, 0
    for _ in range(n):
        hasil *= x
        ops += 1
    return hasil, ops


def pangkat_cepat_iteratif(x, n):
    """Fast exponentiation (exponentiation by squaring), iteratif.
    Jumlah iterasi = jumlah bit n  -> O(log n)."""
    hasil, ops = 1.0, 0
    while n > 0:
        if n & 1:          # bit terendah bernilai 1 -> kalikan ke hasil
            hasil *= x
            ops += 1
        x *= x             # kuadratkan basis
        ops += 1
        n >>= 1            # geser ke bit berikutnya
    return hasil, ops
    


def baca_data(path="population.csv"):
    """Baca population.csv (BPS Provinsi DIY Dalam Angka 2025)."""
    data = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        for baris in csv.DictReader(f):
            data.append({
                "wilayah": baris["wilayah"],
                "tahun_dasar": int(baris["tahun_dasar_proyeksi"]),
                "p0": int(baris["jumlah_penduduk_jiwa"]),
                "r": float(baris["laju_pertumbuhan_desimal"]),
            })
    return data


def proyeksi(p0, r, t, fungsi_pangkat):
    """Hitung P(t) = P0 * (1 + r)^t memakai fungsi pemangkatan yang dipilih."""
    pangkat, ops = fungsi_pangkat(1 + r, t)
    return p0 * pangkat, ops
