"""
benchmark.py - Pengujian & pencatatan running time (Anggota 1)

Menghasilkan:
  hasil_running_time.csv   -> waktu rata-rata & jumlah perkalian per ukuran input
  hasil_skenario.csv       -> skenario terbaik (n = 2^k) vs terburuk (n = 2^k - 1)

Algoritma Anggota 2 (rekursif) otomatis ikut diuji kalau rekursif.py ada dan
punya fungsi  pangkat_cepat_rekursif(x, n) -> (hasil, jumlah_perkalian).
"""
import csv
import math
import sys
import time

from algoritmaga import baca_data, pangkat_cepat_iteratif, pangkat_naif

sys.setrecursionlimit(20000)  # jaga-jaga kalau ada versi rekursif naif O(n)

UKURAN_INPUT = [1, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10000]
PERCOBAAN = 50      # rata-rata dari 50 percobaan (seperti poster contoh)
PANGGIL_PER_PERCOBAAN = 100   # fungsi cepat hanya mikrodetik -> dipanggil berulang


def kumpulkan_algoritma():
    algo = {
        "naif": pangkat_naif,
        "cepat_iteratif": pangkat_cepat_iteratif,
    }
    try:
        from rekursif import pangkat_cepat_rekursif
        algo["cepat_rekursif"] = pangkat_cepat_rekursif
    except ImportError:
        print("[info] rekursif.py belum ada -> versi rekursif dilewati.")
    return algo


def ukur(fungsi, x, n):
    """Rata-rata waktu 1 panggilan (mikrodetik) dari PERCOBAAN percobaan."""
    total_ns = 0
    for _ in range(PERCOBAAN):
        mulai = time.perf_counter_ns()
        for _ in range(PANGGIL_PER_PERCOBAAN):
            fungsi(x, n)
        total_ns += time.perf_counter_ns() - mulai
    return total_ns / (PERCOBAAN * PANGGIL_PER_PERCOBAAN) / 1000.0


def validasi(algo, x):
    """Semua algoritma harus sama dengan math.pow sebelum diukur."""
    for n in UKURAN_INPUT:
        acuan = math.pow(x, n)
        for nama, f in algo.items():
            hasil, _ = f(x, n)
            assert math.isclose(hasil, acuan, rel_tol=1e-9), (nama, n)
    print("[ok] semua algoritma cocok dengan math.pow")


def uji_ukuran_input(algo, x):
    print(f"\n{'n':>7} | " + " | ".join(f"{nm + ' us':>20} {'ops':>6}" for nm in algo))
    baris = []
    for n in UKURAN_INPUT:
        rekam = [n]
        kolom = []
        for nama, f in algo.items():
            us = ukur(f, x, n)
            _, ops = f(x, n)
            rekam += [us, ops]
            kolom.append(f"{us:>20.3f} {ops:>6}")
        baris.append(rekam)
        print(f"{n:>7} | " + " | ".join(kolom))

    with open("hasil_running_time.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["n"] + [f"{nm}_{k}" for nm in algo for k in ("us", "ops")])
        w.writerows(baris)


def uji_skenario(algo, x):
    """Terbaik: n = 2^k (hanya 1 bit bernilai 1). Terburuk: n = 2^k - 1 (semua bit 1)."""
    print("\n=== Skenario terbaik vs terburuk (fast exponentiation) ===")
    print(f"{'k':>3} {'n=2^k':>7} {'ops':>5} {'us':>9} | {'n=2^k-1':>8} {'ops':>5} {'us':>9}")
    baris = []
    for k in range(1, 14):
        n_baik, n_buruk = 2 ** k, 2 ** k - 1
        _, o_b = pangkat_cepat_iteratif(x, n_baik)
        _, o_w = pangkat_cepat_iteratif(x, n_buruk)
        t_b = ukur(pangkat_cepat_iteratif, x, n_baik)
        t_w = ukur(pangkat_cepat_iteratif, x, n_buruk)
        print(f"{k:>3} {n_baik:>7} {o_b:>5} {t_b:>9.3f} | {n_buruk:>8} {o_w:>5} {t_w:>9.3f}")
        baris.append([k, n_baik, o_b, t_b, n_buruk, o_w, t_w])

    with open("hasil_skenario.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["k", "n_terbaik", "ops_terbaik", "us_terbaik",
                    "n_terburuk", "ops_terburuk", "us_terburuk"])
        w.writerows(baris)


if __name__ == "__main__":
    # basis = 1 + r DI Yogyakarta; untuk n <= 10.000 tidak overflow
    diy = next(d for d in baca_data() if d["wilayah"] == "DI Yogyakarta")
    basis = 1 + diy["r"]
    print(f"Basis uji: 1 + r = {basis} (DI Yogyakarta)")

    algo = kumpulkan_algoritma()
    validasi(algo, basis)
    uji_ukuran_input(algo, basis)
    uji_skenario(algo, basis)
    print("\nSelesai -> hasil_running_time.csv, hasil_skenario.csv")
