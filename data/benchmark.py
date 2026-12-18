import csv
import gc
import math
import statistics
import sys
import time

from algoritma import baca_data, pangkat_cepat_iteratif, pangkat_naif

sys.setrecursionlimit(20000)  # jaga-jaga kalau ada versi rekursif naif O(n)

UKURAN_INPUT = [1, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10000]
PERCOBAAN = 50                # median dari 50 percobaan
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


def satu_percobaan(fungsi, x, n):
    """Waktu rata-rata 1 panggilan (mikrodetik) dalam satu percobaan."""
    mulai = time.perf_counter_ns()
    for _ in range(PANGGIL_PER_PERCOBAAN):
        fungsi(x, n)
    selesai = time.perf_counter_ns()
    return (selesai - mulai) / PANGGIL_PER_PERCOBAAN / 1000.0


def ukur_banyak(tugas, x):
    """tugas: dict {kunci: (fungsi, n)} -> dict {kunci: median waktu us}.
    Semua tugas diukur bergiliran di setiap putaran (round-robin)."""
    catatan = {k: [] for k in tugas}
    gc.disable()
    try:
        for fungsi, n in tugas.values():          # pemanasan
            satu_percobaan(fungsi, x, n)
        for _ in range(PERCOBAAN):
            for k, (fungsi, n) in tugas.items():
                catatan[k].append(satu_percobaan(fungsi, x, n))
    finally:
        gc.enable()
    return {k: statistics.median(v) for k, v in catatan.items()}


def validasi(algo, x):
    """Semua algoritma harus sama dengan math.pow sebelum diukur."""
    for n in UKURAN_INPUT:
        acuan = math.pow(x, n)
        for nama, f in algo.items():
            hasil, _ = f(x, n)
            assert math.isclose(hasil, acuan, rel_tol=1e-9), (nama, n)
    print("[ok] semua algoritma cocok dengan math.pow")


def uji_ukuran_input(algo, x):
    tugas = {(n, nama): (f, n) for n in UKURAN_INPUT for nama, f in algo.items()}
    waktu = ukur_banyak(tugas, x)

    print(f"\n{'n':>7} | " + " | ".join(f"{nm + ' us':>20} {'ops':>6}" for nm in algo))
    baris = []
    for n in UKURAN_INPUT:
        rekam, kolom = [n], []
        for nama, f in algo.items():
            us = waktu[(n, nama)]
            _, ops = f(x, n)
            rekam += [us, ops]
            kolom.append(f"{us:>20.3f} {ops:>6}")
        baris.append(rekam)
        print(f"{n:>7} | " + " | ".join(kolom))

    with open("hasil_running_time.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["n"] + [f"{nm}_{k}" for nm in algo for k in ("us", "ops")])
        w.writerows(baris)


def uji_skenario(x):
    """Terbaik: n = 2^k (hanya 1 bit bernilai 1). Terburuk: n = 2^k - 1 (semua bit 1)."""
    ks = range(1, 14)
    tugas = {}
    for k in ks:
        tugas[(k, "baik")] = (pangkat_cepat_iteratif, 2 ** k)
        tugas[(k, "buruk")] = (pangkat_cepat_iteratif, 2 ** k - 1)
    waktu = ukur_banyak(tugas, x)

    print("\n=== Skenario terbaik vs terburuk (fast exponentiation iteratif) ===")
    print(f"{'k':>3} {'n=2^k':>7} {'ops':>5} {'us':>9} | {'n=2^k-1':>8} {'ops':>5} {'us':>9}")
    baris = []
    for k in ks:
        n_baik, n_buruk = 2 ** k, 2 ** k - 1
        _, o_b = pangkat_cepat_iteratif(x, n_baik)
        _, o_w = pangkat_cepat_iteratif(x, n_buruk)
        t_b, t_w = waktu[(k, "baik")], waktu[(k, "buruk")]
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
    uji_skenario(basis)
    print("\nSelesai -> hasil_running_time.csv, hasil_skenario.csv")