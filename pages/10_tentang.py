import pandas as pd
import streamlit as st

from lajur import ui

ui.header("Tentang LAJUR & Model Bisnis", "Layanan Analitik Jalur & Urban Rute — dari dashboard publik menjadi produk analitik transportasi")

c1, c2 = st.columns([1.2, 1])
with c1:
    st.subheader("Masalah yang Diselesaikan")
    st.markdown(
        "Data transportasi Semarang tersebar di BPS, portal Satu Data, siaran pers KAI, berita, dan jurnal — dengan angka "
        "yang sering berbeda. Pengambil keputusan butuh **satu tempat** yang menyatukan data, menjelaskan sumbernya, "
        "dan langsung menjawab pertanyaan: *koridor mana yang perlu bus tambahan? kecamatan mana yang belum terlayani? "
        "berapa subsidi per penumpang?*"
    )
    st.subheader("Fitur Utama")
    st.markdown(
        "- **5 modul data** + beranda: Trans Semarang, Trans Jateng, kendaraan pribadi, kereta api & antarmoda, peta mobilitas\n"
        "- **Peta berlapis** (Leaflet + OpenStreetMap) dengan analisis otomatis titik macet yang belum dilewati bus\n"
        "- **Prediksi ML** dengan pemilihan model otomatis (LOOCV) dan interval prediksi\n"
        "- **Prioritas wilayah ML**: K-Means + indeks prioritas dengan bobot yang bisa diatur\n"
        "- **Simulator kebijakan**: tambah armada, pindah moda & emisi, tarif & subsidi\n"
        "- **Transparansi**: label sumber & tanggal di setiap angka, katalog data, unduh CSV/ZIP, laporan otomatis"
    )
with c2:
    st.subheader("Pengguna & Manfaat")
    st.markdown(
        "- **Warga** — mengenal pilihan rute, koridor yang padat\n"
        "- **Pemerintah (Dishub, Bappeda, BLU)** — dasar penambahan armada, evaluasi subsidi, pemantauan peremajaan\n"
        "- **Operator bus** — beban per koridor, kebutuhan armada\n"
        "- **Mahasiswa, peneliti, jurnalis** — data terkumpul lengkap dengan sumber\n"
        "- **Konsultan & pengembang properti** — aksesibilitas angkutan umum per wilayah"
    )

st.divider()
st.subheader("Model Bisnis (rancangan)")
st.caption("Harga ilustratif untuk keperluan tugas/presentasi — sesuaikan dengan riset pasar.")
tiers = pd.DataFrame([
    ["Publik", "Gratis", "Warga, mahasiswa", "Semua grafik & peta, unduh CSV, laporan ringkas"],
    ["Pro", "Rp99 rb / bulan", "Peneliti, jurnalis, konsultan",
     "Prediksi & simulator lanjutan, ekspor PDF, API data, notifikasi data baru"],
    ["Instansi", "Rp150–300 jt / tahun", "Dishub, BLU, Bappeda, operator",
     "Integrasi data tiket tap-in & GPS bus, dashboard internal, pelatihan, SLA"],
    ["White-label", "Proyek per kota", "Pemda lain (Solo, Jogja, Surabaya, dll.)",
     "Platform LAJUR untuk kota lain dengan data mereka sendiri"],
], columns=["Paket", "Harga", "Target", "Isi"])
st.dataframe(tiers, hide_index=True, width="stretch")

c1, c2 = st.columns(2)
with c1:
    st.subheader("Keunggulan Dibanding Alternatif")
    st.markdown(
        "- Platform perencanaan transit global (mis. Remix/Via, Optibus) kuat untuk analisis ridership & cakupan layanan, "
        "tetapi mahal dan butuh data GTFS lengkap — LAJUR dimulai dari **data publik Indonesia yang tersedia sekarang**.\n"
        "- Portal Satu Data menyajikan tabel mentah; LAJUR menambahkan **konteks, perbandingan, prediksi, dan simulasi**.\n"
        "- Berbahasa Indonesia, terbuka (CSV), dan mudah direplikasi ke kota lain."
    )
with c2:
    st.subheader("Peta Jalan Pengembangan")
    st.markdown(
        "1. **v1 (sekarang)** — data publik, peta skematik, model tren & segmentasi\n"
        "2. **v2** — geometri halte & jalur dari GTFS/OpenStreetMap, analisis jangkauan jalan kaki 400–500 m per halte\n"
        "3. **v3** — data tap-in kartu per halte & GPS bus: headway, ketepatan waktu, beban per jam\n"
        "4. **v4** — lapisan macet real-time (Google/TomTom), peringatan banjir BMKG, model peramalan bulanan (SARIMA/Prophet)"
    )

st.divider()
st.caption("Dibangun dengan Python · Streamlit · Plotly · Folium/Leaflet · scikit-learn · statsmodels. "
           "Data per Desember 2026. Kode & data bersifat terbuka untuk keperluan akademik.")
