import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

from lajur import data as D
from lajur import models as M
from lajur import peta, ui

ui.header("Peta Mobilitas", "Titik rawan macet, jalur bus, terminal, stasiun, dan kawasan rawan banjir/rob — lapisan bisa dinyalakan/dimatikan")
ui.jenis("Deskriptif", "Diagnostik")

st.info("Titik ditandai manual dari berita & jurnal (bukan data real-time) dan koordinatnya perkiraan. "
        "Klik penanda untuk melihat penyebab, waktu, dan sumber.", icon="ℹ️")

r = D.rute()
semua = list(r["rute"].keys())
c1, c2 = st.columns([3, 1])
pilih = c1.multiselect("Filter jalur", semua, default=semua)
radius = c2.slider("Radius 'terlayani' (m)", 200, 1500, 500, 100,
                   help="Titik dianggap dilewati bus jika jaraknya ke jalur ≤ radius ini.")

kec = D.kecamatan()
m = peta.peta_dasar(12)
peta.tambah_rute(m, pilih)
peta.tambah_titik(m, ["Rawan macet", "Rawan banjir/rob", "Terminal", "Stasiun", "Bandara", "Pelabuhan"])
peta.tambah_kecamatan(m, kec, "penduduk_per_rute", "Penduduk per rute bus (kecamatan)", show=False)
peta.selesai(m)
st_folium(m, height=600, use_container_width=True, returned_objects=[])
ui.sumber_note("S08;S26;S27;S28;S29;S30;S31;X00")

st.write("")
st.subheader("Apakah titik rawan macet sudah dilewati bus?")
st.caption("Dihitung otomatis: jarak terdekat tiap titik ke jalur yang dipilih (geometri skematik).")
titik = D.load("titik_peta")
sub = {k: r["rute"][k] for k in pilih}
rows = []
for t in titik[titik.kategori.isin(["Rawan macet", "Rawan banjir/rob"])].itertuples():
    if sub:
        jalur, d = M.jarak_ke_rute(t.lat, t.lon, sub)
    else:
        jalur, d = "-", float("inf")
    rows.append({"Kategori": t.kategori, "Lokasi": t.nama, "Jalur terdekat": jalur, "Jarak (m)": round(d),
                 "Status": "✅ Dilewati" if d <= radius else "⚠️ Belum terlayani"})
hasil = pd.DataFrame(rows)
a, b = st.columns([1, 2])
mac = hasil[hasil.Kategori == "Rawan macet"]
with a:
    ui.kartu("Titik rawan macet dilewati jalur bus", f"{(mac['Jarak (m)'] <= radius).sum()} dari {len(mac)}",
             f"radius {radius} m")
    st.write("")
    bnj = hasil[hasil.Kategori == "Rawan banjir/rob"]
    ui.kartu("Titik rawan banjir/rob di dekat jalur bus", f"{(bnj['Jarak (m)'] <= radius).sum()} dari {len(bnj)}",
             "rute yang perlu skenario pengalihan saat banjir")
with b:
    st.dataframe(hasil.sort_values(["Kategori", "Jarak (m)"]), hide_index=True, width="stretch",
                 column_config={"Jarak (m)": st.column_config.NumberColumn(format="%d")})

if len(mac) and (mac["Jarak (m)"] <= radius).all():
    ui.insight("**Semua titik rawan macet sudah dilewati jalur bus**, tetapi tetap macet. Artinya masalah utamanya bukan "
               "cakupan, melainkan **daya tarik & kapasitas bus** dibanding kendaraan pribadi — misalnya jalur khusus bus, "
               "frekuensi, dan armada. Uji skenarionya di *Simulator Kebijakan*.")
st.caption("Versi berikutnya: lapisan kemacetan real-time (Google Maps / TomTom Traffic API) dan peringatan banjir BMKG.")
