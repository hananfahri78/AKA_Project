
import streamlit as st

# Konfigurasi aplikasi
st.set_page_config(
    page_title="Population Growth Analyzer",
    page_icon="📊",
    layout="wide"
)

# Judul aplikasi
st.title("📊 Population Growth Analyzer")

st.write(
    "Web Analisis Perbandingan Algoritma "
    "Fast Exponentiation untuk Proyeksi Penduduk"
)

st.divider()

# Input data
st.header("Input Data Proyeksi Penduduk")

col1, col2 = st.columns(2)

with col1:

    population = st.number_input(
        "Jumlah Penduduk Awal",
        min_value=1,
        value=100000
    )
    
with col2:
    growth = st.number_input(
        "Pertumbuhan Penduduk (%)",
        min_value=0.0,
        value=2.0
    )

years = st.number_input(
    "Periode Proyeksi (Tahun)",
    min_value=0,
    value=10
)

if st.button("Hitung Proyeksi", type="primary"):

    base = 1 + growth / 100

    result = population * (base ** years)

    st.divider()

    st.subheader("Hasil Proyeksi")

    st.metric(
        "Estimasi Jumlah Penduduk",
        f"{result:,.0f} jiwa"
    )
