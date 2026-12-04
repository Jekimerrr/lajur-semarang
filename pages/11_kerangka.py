import pandas as pd
import streamlit as st

from lajur import ui

ui.header("Kerangka Analitik", "Empat tingkat analitik data — pertanyaan apa yang dijawab, dengan metode apa, dan di halaman mana")

st.markdown("LAJUR mengikuti alur **Deskriptif → Diagnostik → Prediktif → Preskriptif**, ditambah analitik eksploratif "
            "(segmentasi). Setiap halaman diberi lencana jenis analitik di bawah judulnya.")

cols = st.columns(4)
isi = [
    ("Deskriptif", "Kondisi transportasi saat ini dan perkembangannya",
     "Statistik ringkas, tren, komposisi, rasio per kapita, peta tematik"),
    ("Diagnostik", "Kenapa okupansi tinggi, kenapa tetap macet, siapa pendorong pertumbuhan kendaraan",
     "Kontrafaktual, korelasi Spearman + p-value, dekomposisi, analisis jarak spasial"),
    ("Prediktif", "Berapa kendaraan, penumpang, dan penduduk beberapa tahun lagi",
     "Regresi Linear/Eksponensial/Kuadratik, LOOCV, interval prediksi 80%"),
    ("Preskriptif", "Ke mana bus baru dikirim, kecamatan mana didahulukan, tarif berapa",
     "Optimasi minimax, indeks prioritas berbobot, simulasi what-if"),
]
for c, (j, q, m) in zip(cols, isi):
    bg, fg, ikon, tanya = ui.JENIS_ANALITIK[j]
    c.markdown(f'<div class="lj-card" style="border-top:4px solid {fg}"><div style="font-weight:750;color:{fg}">{ikon} {j}</div>'
               f'<div style="font-weight:650;margin:.3rem 0">{tanya}</div>'
               f'<div class="note" style="font-size:.85rem"><b>Di LAJUR:</b> {q}</div>'
               f'<div class="note" style="font-size:.85rem;margin-top:.4rem"><b>Metode:</b> {m}</div></div>',
               unsafe_allow_html=True)

st.write("")
st.subheader("Peta Pertanyaan → Metode → Halaman")
df = pd.DataFrame([
    ["Deskriptif", "Berapa penumpang & armada angkutan umum?", "KPI, tren, komposisi", "Beranda, Trans Semarang, Trans Jateng"],
    ["Deskriptif", "Seberapa cepat kendaraan pribadi bertambah?", "Tren, CAGR, rasio per 1.000 penduduk", "Kendaraan Pribadi"],
    ["Deskriptif", "Kapan lonjakan penumpang kereta?", "Perbandingan periode puncak", "Kereta Api & Antarmoda"],
    ["Diagnostik", "Mengapa okupansi Trans Jateng >110%?", "Beban per bus per koridor", "Trans Jateng"],
    ["Diagnostik", "Apakah tarif Rp1.000 mempercepat pertumbuhan atau penumpang tertahan kapasitas?",
     "Analisis kontrafaktual (tren sebelum kebijakan vs aktual)", "Diagnostik ①"],
    ["Diagnostik", "Apakah koridor padat sudah jenuh?", "Korelasi Spearman + p-value", "Diagnostik ①"],
    ["Diagnostik", "Apakah layanan bus mengikuti sebaran penduduk?", "Matriks korelasi kecamatan", "Diagnostik ②"],
    ["Diagnostik", "Kendaraan apa yang mendorong pertumbuhan?", "Dekomposisi kontribusi", "Diagnostik ③"],
    ["Diagnostik", "Mengapa tetap macet padahal dilewati bus?", "Jarak titik ke jalur (spasial)", "Peta Mobilitas"],
    ["Prediktif", "Berapa kendaraan / penumpang pada 2030?", "Regresi + LOOCV + interval prediksi", "Prediksi (ML)"],
    ["Eksploratif", "Kecamatan mana yang punya karakter serupa?", "K-Means + PCA + silhouette", "Prioritas Wilayah ②"],
    ["Preskriptif", "Kecamatan mana yang perlu didahulukan?", "Indeks prioritas berbobot", "Prioritas Wilayah ①"],
    ["Preskriptif", "Ke koridor mana N bus baru dikirim?", "Optimasi minimax berkendala anggaran", "Optimasi Armada"],
    ["Preskriptif", "Apa dampak tambah armada, pindah moda, ubah tarif?", "Simulasi what-if", "Simulator Kebijakan"],
], columns=["Jenis", "Pertanyaan", "Metode", "Halaman"])
st.dataframe(df, hide_index=True, width="stretch", height=530,
             column_config={"Jenis": st.column_config.TextColumn(width="small"),
                            "Pertanyaan": st.column_config.TextColumn(width="large"),
                            "Metode": st.column_config.TextColumn(width="medium"),
                            "Halaman": st.column_config.TextColumn(width="medium")})

st.subheader("Alur Cerita Data (untuk presentasi)")
st.markdown(
    "1. **Deskriptif:** kendaraan bermotor ±1,99 juta dan terus naik ±3,8%/tahun; angkutan umum tumbuh pesat tapi okupansi >110%.\n"
    "2. **Diagnostik:** pertumbuhan Trans Jateng 2025 melambat padahal tarif turun → tertahan kapasitas; motor menyumbang "
    "sebagian besar pertambahan kendaraan; titik macet sudah dilewati bus → masalahnya daya saing bus, bukan cakupan.\n"
    "3. **Prediktif:** tanpa intervensi, kendaraan diperkirakan menembus ±2,3–2,4 juta pada 2030.\n"
    "4. **Preskriptif:** alokasikan bus baru secara optimal ke koridor terpadat, dahulukan kecamatan dengan indeks prioritas "
    "tertinggi, dan dorong bus terisi penuh/listrik agar manfaat emisinya nyata.")
