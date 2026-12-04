import plotly.graph_objects as go
import streamlit as st

from lajur import data as D
from lajur import ui

ui.header("Kereta Api & Antarmoda", "Stasiun Tawang & Poncol (KAI Daop 4 Semarang), plus Bandara Ahmad Yani sebagai pembanding")
ui.jenis("Deskriptif", "Diagnostik")

ka = D.load("kereta")
sem = D.load("kereta_semester")
st_ = D.load("kereta_stasiun")
leb = D.load("lebaran_2025_tawang_poncol")
bdr = D.load("bandara")

k1, k2, k3, k4 = st.columns(4)
with k1:
    ui.kartu("Penumpang KA Tawang & Poncol, Lebaran 2025", ui.singkat(497297), "21 Mar – 8 Apr 2025", "S19")
with k2:
    g = (sem.penumpang_semester_1.iloc[-1] / sem.penumpang_semester_1.iloc[-2] - 1) * 100
    ui.kartu("Daop 4, Semester I 2026", ui.singkat(sem.penumpang_semester_1.iloc[-1]), "dibanding Semester I 2025",
             "S24", delta=f"▲ {ui.persen(g)} yoy", delta_baik=True)
with k3:
    ui.kartu("Libur sekolah 2025 (Daop 4)", ui.singkat(1121123), "23 Jun – 13 Jul; ± 48,7 rb/hari", "S21")
with k4:
    gb = (bdr.penumpang.iloc[-1] / bdr.penumpang.iloc[0] - 1) * 100
    ui.kartu("Bandara Ahmad Yani 2025", ui.singkat(bdr.penumpang.iloc[-1]), "penumpang datang + berangkat", "S25",
             delta=f"▲ {ui.persen(gb)} dari 2024", delta_baik=True)

st.write("")
c1, c2 = st.columns(2)
with c1:
    with st.container(border=True):
        st.subheader("Lonjakan Lebaran 2025 — Tawang & Poncol")
        fig = go.Figure()
        for arah, w in [("Berangkat dari Semarang", ui.BIRU), ("Tiba di Semarang", ui.ORANYE)]:
            d = leb[leb.arah == arah]
            fig.add_trace(go.Bar(x=d.fase, y=d.penumpang, name=arah, marker_color=w, marker_cornerradius=4,
                                 text=[ui.singkat(v) for v in d.penumpang], textposition="outside",
                                 hovertemplate="%{x}<br>" + arah + ": %{y:,.0f}<extra></extra>"))
        fig.update_layout(barmode="group", bargap=0.3, bargroupgap=0.08, yaxis=dict(title="penumpang", range=[0, 185000]),
                          legend=dict(y=1.08))
        ui.chart(fig, 330)
        st.caption("Saat arus mudik lebih banyak yang berangkat; saat arus balik lebih banyak yang tiba — "
                   "pola khas Semarang sebagai kota tujuan kerja.")
        ui.sumber_note("S19")
with c2:
    with st.container(border=True):
        st.subheader("Penumpang Daop 4, Semester I")
        fig = go.Figure(go.Bar(x=sem.tahun.astype(str), y=sem.penumpang_semester_1, marker_color=ui.BIRU,
                               marker_cornerradius=4, text=[ui.singkat(v) for v in sem.penumpang_semester_1],
                               textposition="outside", hovertemplate="Semester I %{x}: %{y:,.0f}<extra></extra>"))
        fig.update_layout(yaxis=dict(title="penumpang", range=[0, sem.penumpang_semester_1.max() * 1.18]))
        ui.chart(fig, 330)
        ui.sumber_note("S23;S24")

c1, c2 = st.columns(2)
with c1:
    with st.container(border=True):
        st.subheader("Kedatangan per Stasiun — Libur Sekolah 2025")
        d = st_.sort_values("kedatangan_libur_sekolah_2025")
        warna = [ui.BIRU if "Semarang" in s else ui.ABU for s in d.stasiun]
        fig = go.Figure(go.Bar(y=d.stasiun, x=d.kedatangan_libur_sekolah_2025, orientation="h", marker_color=warna,
                               marker_cornerradius=4, text=[ui.angka(v) for v in d.kedatangan_libur_sekolah_2025],
                               textposition="outside", hovertemplate="%{y}: %{x:,.0f}<extra></extra>"))
        fig.update_layout(xaxis=dict(title="penumpang tiba", range=[0, 200000]))
        ui.chart(fig, 280)
        st.caption("Tawang + Poncol menyerap 307.607 kedatangan — sekitar 55% dari seluruh kedatangan Daop 4 pada periode ini.")
        ui.sumber_note("S21")
with c2:
    with st.container(border=True):
        st.subheader("Momen Puncak Daop 4 Semarang")
        d = ka[ka.cakupan == "Seluruh Daop 4"]
        fig = go.Figure(go.Bar(x=d.periode.str.split(" \\(").str[0], y=d.penumpang, marker_color=ui.BIRU, marker_cornerradius=4,
                               text=[ui.singkat(v) for v in d.penumpang], textposition="outside",
                               customdata=d[["periode", "catatan"]].values,
                               hovertemplate="%{customdata[0]}<br>%{y:,.0f}<br>%{customdata[1]}<extra></extra>"))
        fig.update_layout(yaxis=dict(title="penumpang", range=[0, 1.35e6]))
        ui.chart(fig, 280)
        ui.sumber_note("S20;S21;S22")

with st.container(border=True):
    st.subheader("Implikasi untuk Integrasi Antarmoda")
    st.markdown(
        "- **Feeder stasiun:** Koridor 4 (Tawang) dan Koridor 3A (Poncol) menjadi penghubung utama. Saat lonjakan "
        "Lebaran, kedatangan harian di dua stasiun ini bisa melebihi 10 ribu orang — perlu tambahan frekuensi bus.\n"
        "- **Bandara:** hanya Koridor 5 yang singgah di Bandara Ahmad Yani; layanan bandara malam saat ini tidak beroperasi.\n"
        "- **Rekomendasi data:** minta data tap-in kartu per halte dekat stasiun untuk mengukur penumpang transfer KA → BRT."
    )
    ui.sumber_note("S08;S38")
