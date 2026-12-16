
import pandas as pd
import streamlit as st
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

sys.path.append(str(ROOT / "data"))

# Mengambil 3 fungsi 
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

st.divider()

# Input data
st.header("Data Proyeksi Penduduk")

df = pd.read_csv("population.csv")

wilayah = st.selectbox(
    "Pilih wilayah",
    df["wilayah"]
)

row = df[df["wilayah"] == wilayah].iloc[0]

col1, col2, col3 = st.columns(3)

col1.metric("Jumlah Penduduk", f"{row['jumlah_penduduk_jiwa']:,.0f} jiwa")
col2.metric("Pertumbuhan", f"{row['laju_pertumbuhan_2020_2025_persen']}%")
col3.metric("Tahun Dasar", int(row["tahun_dasar_proyeksi"]))

st.divider()

st.header("Pengaturan Proyeksi")

tahun = st.number_input(
    "Periode proyeksi (tahun)",
    min_value = 1,
    max_value = 100,
    value = 10
)

if st.button("Hitung Proyeksi", type = "primary"):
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
    
    st.dataframe(data_hasil, hide_index=True, use_container_width=True)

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

    # st.line_chart(
    #     data_grafik,
    #     x = "Tahun",
    #     y = "Jumlah Penduduk" 
    # )
    import altair as alt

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
        x=alt.X(
            "Tahun:O",
            title="Tahun",
            axis=alt.Axis(labelAngle=0)
        ),
        y=alt.Y(
            "Jumlah Penduduk:Q",
            title="Jumlah Penduduk (jiwa)",
            scale=alt.Scale(
                domain=[batas_bawah, batas_atas],
                nice=False,
                zero=False
            )
        ),
        tooltip=[
            alt.Tooltip("Tahun:O", title="Tahun"),
            alt.Tooltip(
                "Jumlah Penduduk:Q",
                title="Jumlah Penduduk",
                format=",.0f"
            )
        ]
    ).properties(
        height=350
    )

    # Menampilkan grafik
    st.altair_chart(
        grafik,
        use_container_width=True
    )