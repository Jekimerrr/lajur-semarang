import plotly.graph_objects as go
import streamlit as st

from lajur import data as D
from lajur import ui

ui.header("Kendaraan Pribadi", "Pertumbuhan kendaraan bermotor terdaftar di Kota Semarang dan perbandingannya dengan angkutan umum")
ui.jenis("Deskriptif", "Diagnostik")

kb = D.load("kendaraan")
pdk = D.load("penduduk").set_index("tahun").penduduk

c1, _ = st.columns([1, 2])
mode = c1.radio("Sumber data tren", ["Hanya BPS (konsisten)", "BPS + Korlantas (lebih baru)"], horizontal=False)
seri = kb[kb.lembaga == "BPS Jateng"] if mode.startswith("Hanya") else kb

bps = kb[kb.lembaga == "BPS Jateng"].set_index("tahun")
c23 = kb[kb.tahun == 2023].iloc[0]
cagr = ((bps.total.loc[2024] / bps.total.loc[2018]) ** (1 / 6) - 1) * 100
pribadi_23 = c23.sepeda_motor + c23.mobil_penumpang

k1, k2, k3, k4 = st.columns(4)
with k1:
    last = seri.sort_values("tahun").iloc[-1]
    ui.kartu(f"Kendaraan terdaftar ({last.periode if last.periode != 'Tahunan' else int(last.tahun)})",
             ui.singkat(last.total), last.lembaga, last.sumber)
with k2:
    ui.kartu("Pertumbuhan rata-rata", ui.persen(cagr), "per tahun, 2018–2024 (BPS)", "S16;S13", delta=f"≈ +{ui.singkat((bps.total.loc[2024] - bps.total.loc[2018]) / 6)} kendaraan/tahun",
             delta_baik=False)
with k3:
    ui.kartu("Kendaraan per 1.000 penduduk", ui.angka(c23.total / pdk.loc[2023] * 1000), "2023", "S12;S17")
with k4:
    ui.kartu("Porsi sepeda motor", ui.persen(c23.sepeda_motor / c23.total * 100), "dari seluruh kendaraan, 2023", "S12")

st.write("")
c1, c2 = st.columns([1.1, 1])
with c1:
    with st.container(border=True):
        st.subheader("Tren Jumlah Kendaraan Bermotor")
        s = seri.sort_values("tahun")
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=s.tahun, y=s.total, mode="lines+markers", line=dict(color=ui.BIRU, width=2),
                                 marker=dict(size=9, color=[ui.BIRU if l.startswith("BPS") else ui.ORANYE for l in s.lembaga]),
                                 customdata=s[["periode", "lembaga"]].values, name="Total",
                                 hovertemplate="%{customdata[0]} %{x}<br>%{y:,.0f} unit<br>%{customdata[1]}<extra></extra>"))
        fig.add_annotation(x=s.tahun.iloc[-1], y=s.total.iloc[-1], text=ui.singkat(s.total.iloc[-1]),
                           yshift=16, showarrow=False, font=dict(color=ui.TEKS2))
        fig.add_annotation(x=s.tahun.iloc[0], y=s.total.iloc[0], text=ui.singkat(s.total.iloc[0]),
                           yshift=-18, showarrow=False, font=dict(color=ui.TEKS2))
        fig.update_layout(yaxis=dict(title="unit", rangemode="tozero"), xaxis=dict(dtick=1, tickformat="d"), showlegend=False)
        ui.chart(fig, 330)
        st.caption("Titik oranye = data Korlantas (registrasi, per tanggal). Data 2019, 2020, 2022 belum terkumpul.")
        ui.sumber_note("S16;S12;S13;S14;S15")
with c2:
    with st.container(border=True):
        st.subheader("Komposisi Jenis Kendaraan")
        rows = [("2023 (BPS)", kb[kb.tahun == 2023].iloc[0]), ("Apr 2025 (Korlantas)", kb[kb.tahun == 2025].iloc[0])]
        jenis = [("sepeda_motor", "Sepeda motor", ui.BIRU), ("mobil_penumpang", "Mobil penumpang", ui.ORANYE),
                 ("mobil_barang", "Mobil barang/truk", ui.AQUA), ("bus", "Bus", ui.KUNING)]
        fig = go.Figure()
        for col, nama, w in jenis:
            vals = [r[col] for _, r in rows]
            tots = [r["total"] for _, r in rows]
            fig.add_trace(go.Bar(y=[l for l, _ in rows], x=[v / t * 100 for v, t in zip(vals, tots)], name=nama,
                                 orientation="h", marker_color=w, marker_line=dict(color="white", width=2),
                                 customdata=vals,
                                 hovertemplate=nama + ": %{x:.1f}%<br>%{customdata:,.0f} unit<extra></extra>"))
        fig.update_layout(barmode="stack", xaxis=dict(title="% dari total", range=[0, 100], dtick=25), legend=dict(y=1.12, traceorder="normal"),
                          bargap=0.45)
        ui.chart(fig, 260)
        a, b = st.columns(2)
        a.metric("Sepeda motor (2023)", ui.angka(c23.sepeda_motor))
        b.metric("Mobil penumpang (2023)", ui.angka(c23.mobil_penumpang))
        ui.sumber_note("S12;S14")

st.write("")
with st.container(border=True):
    st.subheader("Kendaraan Pribadi vs Kapasitas Angkutan Umum")
    a, b, c = st.columns(3)
    with a:
        ui.kartu("Kendaraan pribadi per 1 bus Trans Semarang", ui.angka(pribadi_23 / D.k("ts_armada_2025a")),
                 "motor + mobil penumpang 2023 ÷ 287 bus", "S12;S01")
    with b:
        harian = 13_135_009 / 366
        ui.kartu("Pangsa perjalanan Trans Semarang (perkiraan)", ui.persen(harian / D.k("perjalanan_harian") * 100),
                 f"{ui.angka(harian)} pnp/hari (2024) ÷ 2,82 jt perjalanan bermotor/hari (2020)", "S06;S34")
    with c:
        ui.kartu("Perjalanan bermotor per hari", ui.singkat(D.k("perjalanan_harian")), "2020; diproyeksi naik 105% pada 2030",
                 "S34")
    st.caption("Perkiraan pangsa memadukan data tahun yang berbeda (2020 & 2024), jadi hanya indikasi skala. "
               "Survei asal–tujuan (O-D) Dishub diperlukan untuk angka pangsa moda yang akurat.")
