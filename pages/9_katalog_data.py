import io
import zipfile
from datetime import date

import pandas as pd
import streamlit as st

from lajur import data as D
from lajur import ui

ui.header("Katalog Data & Sumber", "Semua data dashboard bisa diperiksa, diunduh, dan ditelusuri ke sumber aslinya")

KATALOG = {
    "kpi": "Indikator tunggal (armada, tarif, biaya, okupansi, dll.)",
    "trans_semarang_tahunan": "Penumpang Trans Semarang per tahun",
    "trans_semarang_armada": "Komposisi armada Trans Semarang 2025",
    "trans_semarang_koridor": "Daftar koridor, feeder, jam operasi, kecamatan yang dilalui",
    "trans_jateng_tahunan": "Penumpang Trans Jateng per tahun",
    "trans_jateng_koridor": "Penumpang & armada per koridor Trans Jateng 2024–2025",
    "kendaraan": "Jumlah kendaraan bermotor Kota Semarang per jenis",
    "penduduk": "Jumlah penduduk Kota Semarang 2020–2024",
    "kecamatan": "Kecamatan: persentase penduduk, kepadatan, koordinat pusat (perkiraan)",
    "kereta": "Penumpang KA pada momen puncak",
    "kereta_semester": "Penumpang KAI Daop 4 per Semester I",
    "kereta_stasiun": "Kedatangan per stasiun, libur sekolah 2025",
    "lebaran_2025_tawang_poncol": "Arus mudik & balik Lebaran 2025, Tawang + Poncol",
    "bandara": "Penumpang Bandara Ahmad Yani",
    "titik_peta": "Titik rawan macet, rawan banjir/rob, terminal, stasiun",
    "sumber": "Daftar sumber + tautan",
}

c1, c2 = st.columns([2, 1])
nama = c1.selectbox("Pilih dataset", list(KATALOG), format_func=lambda k: f"{k}.csv — {KATALOG[k]}")
df = D.load(nama)
c2.write("")
c2.download_button(f"Unduh {nama}.csv", df.to_csv(index=False).encode(), file_name=f"{nama}.csv", mime="text/csv",
                   width="stretch")
st.dataframe(df, hide_index=True, width="stretch")

buf = io.BytesIO()
with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
    for k in KATALOG:
        z.writestr(f"{k}.csv", D.load(k).to_csv(index=False))
    z.write(D.DATA_DIR / "rute_perkiraan.json", "rute_perkiraan.json")
st.download_button("⬇️ Unduh semua data (ZIP)", buf.getvalue(), file_name="lajur_semarang_data.zip", mime="application/zip")

st.divider()
st.subheader("Daftar Sumber")
src = D.load("sumber")
st.dataframe(src, hide_index=True, width="stretch",
             column_config={"url": st.column_config.LinkColumn("Tautan", display_text="buka")})

st.divider()
c1, c2 = st.columns(2)
with c1:
    st.subheader("Catatan Kualitas Data")
    st.markdown(
        "- **Armada Trans Semarang berbeda antar sumber** (287, 304, 283, 132 beroperasi) karena waktu & definisi berbeda. "
        "Semua angka ditampilkan dengan tanggalnya.\n"
        "- **BPS vs Korlantas**: BPS = rekap tahunan; Korlantas = registrasi ERI per tanggal. Jangan dicampur tanpa catatan.\n"
        "- **Penduduk 2024**: 1.708.833 (BPS 2025, dipakai di sini) vs 1.702.379 (edisi lain, di dokumen konsep).\n"
        "- **Trans Jateng 2023** hanya Jan–Agu (parsial) — tidak dipakai melatih model.\n"
        "- **Tarif umum Trans Jateng**: Kepgub 2025 menetapkan Rp5.000; beberapa media 2026 masih menyebut ±Rp4.000.\n"
        "- **Koordinat & jalur** (kode sumber X00) adalah perkiraan tim; jalur digambar skematik antar titik penting.\n"
        "- Sebagian ringkasan rute Fortune IDN ditulis dengan bantuan AI (disebut di artikelnya) — dicocokkan dengan Wikipedia & Kemenhub."
    )
with c2:
    st.subheader("Data yang Masih Perlu Dicari")
    st.dataframe(pd.DataFrame([
        ["Penumpang Trans Semarang per koridor per bulan", "Permohonan PPID Kota Semarang / BLU Trans Semarang"],
        ["Penumpang Trans Semarang 2011–2021 & 2025", "PPID Kota Semarang; laporan kinerja (LKjIP) Dishub"],
        ["Kendaraan 2019, 2020, 2022 per jenis", "BPS Jateng — tabel kendaraan menurut kab/kota"],
        ["Lokasi halte & geometri jalur (GTFS)", "Aplikasi/situs Trans Semarang, OpenStreetMap"],
        ["Titik kemacetan resmi", "Dishub Kota Semarang, ATCS, jurnal Undip/Unnes"],
        ["Penumpang KA tahunan per stasiun", "BPS Statistik Transportasi / KAI Daop 4"],
        ["Peta rawan banjir & rob", "BPBD Kota Semarang (Peta Kerawanan 2022)"],
    ], columns=["Data", "Cara mendapatkan"]), hide_index=True, width="stretch")

st.divider()
st.subheader("Laporan Ringkas Otomatis")
ts = D.load("trans_semarang_tahunan")
tj = D.load("trans_jateng_tahunan")
kb = D.load("kendaraan")
lap = f"""# Laporan Ringkas LAJUR Semarang
Dibuat: {date.today():%d-%m-%Y}

## Angkutan umum
- Penumpang Trans Semarang 2024: {ui.angka(ts.penumpang.iloc[-1])} orang (Kemenhub, Mei 2025)
- Armada Trans Semarang: {int(D.k('ts_armada_2025b'))} bus (Mei 2025); {int(D.k('ts_operasi_2026'))} beroperasi saat peremajaan (Agt 2026)
- Target peremajaan 2026: {int(D.k('ts_target_remaja'))} dari {int(D.k('ts_armada_2026'))} armada; {int(D.k('ts_bus_listrik'))} bus listrik di Koridor 1
- Penumpang Trans Jateng 2025: {ui.angka(tj.penumpang.iloc[-1])} orang, okupansi >110%

## Kendaraan pribadi
- Kendaraan bermotor 2024: {ui.angka(1985109)} unit (BPS); April 2025: {ui.angka(1991877)} unit (Korlantas)
- Pertumbuhan rata-rata 2018–2024: {ui.persen(((1985109/1588190)**(1/6)-1)*100)} per tahun

## Kereta api
- Tawang & Poncol melayani 497.297 penumpang selama Lebaran 2025 (KAI)
- KAI Daop 4 Semester I 2026: 7.260.073 penumpang (+10,2% yoy)

Sumber lengkap: lihat sumber.csv di paket data.
"""
st.download_button("Unduh laporan (Markdown)", lap.encode(), file_name="laporan_lajur.md", mime="text/markdown")
with st.expander("Pratinjau laporan"):
    st.markdown(lap)
