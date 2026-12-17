# Package
import pandas as pd
import streamlit as st
import sys
import timeit
from pathlib import Path
import altair as alt


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"

sys.path.insert(0, str(DATA_DIR))

# Mengambil 3 fungsi algoritma
from algoritma import pangkat_naif, pangkat_cepat_iteratif
from rekursif import pangkat_cepat_rekursif

# Konfigurasi aplikasi
st.set_page_config(
    page_title="Fast Exponentiation",
    page_icon="📊",
    layout="wide"
)

# Judul aplikasi
st.title("📊 Population Growth Analyzer")

st.caption(
    "Perbandingan Algoritma Fast Exponentiation "
    "untuk Proyeksi Penduduk"
)

st.write(
    "Kelompok aaaaaaKA |",
    " Hanan Fahri Abiyyu (109082500131) |",
    " Raga Prasetyo (109082500028) "
)

st.divider()

# Input data
st.header("Data Proyeksi Penduduk")

df = pd.read_csv(DATA_DIR / "population.csv")

wilayah = st.sidebar.selectbox(
    "Pilih wilayah",
    df["wilayah"]
)

row = df[df["wilayah"] == wilayah].iloc[0]

col1, col2, col3 = st.columns(3)

col1.metric("Jumlah Penduduk", f"{row['jumlah_penduduk_jiwa']:,.0f} jiwa", border = True)
col2.metric("Pertumbuhan", f"{row['laju_pertumbuhan_2020_2025_persen']}%", border = True)
col3.metric("Tahun Dasar", int(row["tahun_dasar_proyeksi"]), border = True)

st.divider()

st.sidebar.header("Pengaturan Proyeksi")

tahun = st.sidebar.number_input(
    "Periode proyeksi (tahun)",
    min_value = 1,
    max_value = 100,
    value = 10
)


# TOMBOL DLL

if st.sidebar.button("Hitung Proyeksi", type = "primary"):
    p0 = int(row["jumlah_penduduk_jiwa"])
    r = float(row["laju_pertumbuhan_desimal"])
    n = int(tahun)

    basis = 1 + r

    # 3 Algoritma
    hasil_naif, ops_naif = pangkat_naif(basis, n)

    hasil_iteratif, ops_iteratif = pangkat_cepat_iteratif(basis, n)

    hasil_rekursif, ops_rekursif = pangkat_cepat_rekursif(basis, n)

    # Ubah hasil pangkat ke proyeksi penduduk
    proyeksi_naif = p0 * hasil_naif
    proyeksi_iteratif = p0 * hasil_iteratif
    proyeksi_rekursif = p0 * hasil_rekursif

    st.divider()
    st.subheader("Hasil Perbandingan Algoritma")

    data_hasil = pd.DataFrame({
        "Algoritma": [
            "Naif",
            "Cepat Iteratif",
            "Cepat Rekursif"
        ],
        "Estimasi Penduduk": [
            round(proyeksi_naif),
            round(proyeksi_iteratif),
            round( proyeksi_rekursif)
        ],
        "Jumlah Perkalian": [
            ops_naif,
            ops_iteratif,
            ops_rekursif
        ]
    })
    
    st.dataframe(data_hasil, hide_index = True, use_container_width = True)

    # Membuat data untuk grafik proyeksi
    tahun_dasar = int(row["tahun_dasar_proyeksi"])

    daftar_tahun = []
    daftar_penduduk = []

    for i in range(n + 1):
        hasil_pangkat, _ = pangkat_cepat_iteratif(basis, i)

        jumlah = p0 * hasil_pangkat

        daftar_tahun.append(tahun_dasar + i)
        daftar_penduduk.append(round(jumlah))

        # Menyusun data grafik
    data_grafik = pd.DataFrame({
        "Tahun": daftar_tahun,
        "Jumlah Penduduk": daftar_penduduk
    })

    # st.dataframe(data_grafik, hide_index=True)

    st.divider()
    st.subheader("Grafik Proyeksi Penduduk")


    nilai_min = min(daftar_penduduk)
    nilai_max = max(daftar_penduduk)

    jarak = nilai_max - nilai_min
    margin = max(jarak * 0.15, nilai_max * 0.005)

    batas_bawah = max(0, nilai_min - margin)
    batas_atas = nilai_max + margin

    # Buat grafik
    grafik = alt.Chart(data_grafik).mark_line(
        point = True,
        strokeWidth = 3
    ).encode(
        x = alt.X(
            "Tahun:O",
            title = "Tahun",
            axis = alt.Axis(labelAngle=0)
        ),
        y = alt.Y(
            "Jumlah Penduduk:Q",
            title = "Jumlah Penduduk (jiwa)",
            scale = alt.Scale(
                domain = [batas_bawah, batas_atas],
                nice = False,
                zero = False
            )
        ),
        tooltip = [
            alt.Tooltip("Tahun:O", title = "Tahun"),
            alt.Tooltip(
                "Jumlah Penduduk:Q",
                title = "Jumlah Penduduk",
                format = ",.0f"
            )
        ]
    ).properties(
        height = 350
    )

    # Menampilkan grafik
    st.altair_chart(
        grafik,
        use_container_width=True
    )


#                       UJI RUNNING TIME
st.divider()
st.header("Uji Running Time")

daftar_algoritma = {
    "Naif": pangkat_naif,
    "Cepat Iteratif": pangkat_cepat_iteratif,
    "Cepat Rekursif": pangkat_cepat_rekursif
}

pilihan = st.sidebar.multiselect(
    "Pilih algoritma",
    list(daftar_algoritma),
    default = ["Cepat Iteratif", "Cepat Rekursif"]
)

ukuran = st.sidebar.number_input(
    "Ukuran input (n)",
    min_value = 1,
    max_value = 10000,
    value = 1000
)

if st.sidebar.button("Uji Running Time"):
    if not pilihan:
        st.warning("Pilih minimal satu algoritma")
    else:
        basis_uji = 1 + float(row["laju_pertumbuhan_desimal"])
        daftar_waktu = []

        for nama in pilihan:
            fungsi = daftar_algoritma[nama]

            sampel = timeit.repeat(
                lambda: fungsi(basis_uji, int(ukuran)),
                number = 200,
                repeat = 7
            )
            waktu = sorted(sampel)[3] / 200 * 1_000_000
            daftar_waktu.append(round(waktu, 2))

        data_waktu = pd.DataFrame({
            "Algoritma": pilihan,
            "n": int(ukuran),
            "Running Time (µs)": daftar_waktu
        })

        st.dataframe(data_waktu, hide_index = True, use_container_width = True)

        batang = alt.Chart(data_waktu).encode(
            x = alt.X("Running Time (µs):Q", title = "Running Time (µs)"),
            y = alt.Y("Algoritma:N", title = None, sort = None)
        )

        label = batang.mark_text(align = "left", dx = 5).encode(
            text = alt.Text("Running Time (µs):Q", format = ".2f")
        )

        st.subheader("Grafik Running Time")
        st.altair_chart(
            (batang.mark_bar() + label).properties(height = 220),
            use_container_width = True
        )


#                       GRAFIK PERBANDINGAN RUNNING TIME

st.divider()
st.header("Grafik Perbandingan Running Time")

# Import file benchmark
file_benchmark = ROOT / "data" / "hasil_running_time.csv"

# Membaca hasil benchmark
df_benchmark = pd.read_csv(file_benchmark)

# Mengubah ke format grafik
data_benchmark = df_benchmark.melt(
    id_vars = "n",
    value_vars = [
        "naif_us",
        "cepat_iteratif_us",
        "cepat_rekursif_us",
    ],
    var_name = "Algoritma",
    value_name = "Waktu Eksekusi (µs)"
)

nama_algoritma = {
    "naif_us": "Naif",
    "cepat_iteratif_us": "Fast Iteratif",
    "cepat_rekursif_us": "Fast Rekursif"
}

data_benchmark["Algoritma"] = (
    data_benchmark["Algoritma"].map(nama_algoritma)
)


# Membuat grafik perbandingan waktu
grafik_benchmark = alt.Chart(data_benchmark).mark_line(
    point = True,
    strokeWidth = 2.5
).encode(
    x = alt.X(
        "n:Q",
        title = "Ukuran Input (n)",
        scale = alt.Scale(type = "log")
    ),
    y = alt.Y(
        "Waktu Eksekusi (µs):Q",
        title = "Waktu Eksekusi (mikrodetik)",
        scale = alt.Scale(type = "log")
    ),
    color = alt.Color(
        "Algoritma:N",
        title = "Algoritma"
    ),
    tooltip = [
        alt.Tooltip("n:Q", title = "Ukuran Input"),
        alt.Tooltip("Algoritma:N", title = "Algoritma"),
        alt.Tooltip(
            "Waktu Eksekusi (µs):Q",
            title = "Waktu (µs)",
            format = ".4f"
        )
    ]
).properties(
    height = 400
)

st.altair_chart(
    grafik_benchmark,
    use_container_width = True
)