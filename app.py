"""LAJUR Semarang — Layanan Analitik Jalur & Urban Rute.

Jalankan:  streamlit run app.py
"""
import streamlit as st

st.set_page_config(
    page_title="LAJUR Semarang · Dashboard Transportasi",
    page_icon="🚌",
    layout="wide",
    initial_sidebar_state="auto",
)

from lajur import ui  # noqa: E402  (impor setelah set_page_config)

ui.setup_css()
ui.sidebar_brand()

pages = {
    "Dashboard": [
        st.Page("pages/0_beranda.py", title="Beranda", icon=":material/dashboard:", default=True),
        st.Page("pages/1_trans_semarang.py", title="Trans Semarang", icon=":material/directions_bus:"),
        st.Page("pages/2_trans_jateng.py", title="Trans Jateng", icon=":material/airport_shuttle:"),
        st.Page("pages/3_kendaraan_pribadi.py", title="Kendaraan Pribadi", icon=":material/two_wheeler:"),
        st.Page("pages/4_kereta_api.py", title="Kereta Api & Antarmoda", icon=":material/train:"),
        st.Page("pages/5_peta_mobilitas.py", title="Peta Mobilitas", icon=":material/map:"),
    ],
    "Analitik": [
        st.Page("pages/11_kerangka.py", title="Kerangka Analitik", icon=":material/account_tree:"),
        st.Page("pages/12_diagnostik.py", title="Diagnostik", icon=":material/troubleshoot:"),
        st.Page("pages/6_prediksi.py", title="Prediksi (ML)", icon=":material/insights:"),
        st.Page("pages/7_prioritas_wilayah.py", title="Prioritas Wilayah (ML)", icon=":material/hub:"),
        st.Page("pages/13_optimasi.py", title="Optimasi Armada", icon=":material/route:"),
        st.Page("pages/8_simulator.py", title="Simulator Kebijakan", icon=":material/tune:"),
    ],
    "Info": [
        st.Page("pages/9_katalog_data.py", title="Katalog Data & Sumber", icon=":material/dataset:"),
        st.Page("pages/10_tentang.py", title="Tentang & Model Bisnis", icon=":material/info:"),
    ],
}

nav = st.navigation(pages)

with st.sidebar:
    st.divider()
    st.caption("Data publik: BPS, Pemprov Jateng, BLU Trans Semarang, KAI, Korlantas, media. "
               "Setiap angka mencantumkan sumber & tanggal. Versi data: Desember 2026.")

nav.run()
