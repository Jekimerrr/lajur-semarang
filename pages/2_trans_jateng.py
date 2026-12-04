import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from lajur import data as D
from lajur import ui

ui.header("Trans Jateng", "BRT aglomerasi milik Pemprov Jawa Tengah — 7 koridor, 3 di antaranya berawal di Kota Semarang")
ui.jenis("Deskriptif", "Diagnostik")

tj = D.load("trans_jateng_tahunan")
kor = D.load("trans_jateng_koridor")

c1, c2 = st.columns([3, 1])
hanya_smg = c2.toggle("Hanya koridor Kota Semarang", value=False)
opsi = kor[kor.lewat_kota_semarang == "ya"].koridor.tolist() if hanya_smg else kor.koridor.tolist()
pilih = c1.multiselect("Filter koridor", opsi, default=opsi)
if not pilih:
    st.info("Pilih minimal satu koridor.")
    st.stop()
kf = kor[kor.koridor.isin(pilih)].copy()

k1, k2, k3, k4 = st.columns(4)
with k1:
    ui.kartu("Penumpang 2025 (koridor terpilih)", ui.singkat(kf.penumpang_2025.sum()),
             f"{len(kf)} dari 7 koridor", "S09")
with k2:
    g = (kf.penumpang_2025.sum() / kf.penumpang_2024.sum() - 1) * 100
    ui.kartu("Pertumbuhan 2024 → 2025", ui.persen(g), "koridor terpilih", "S09",
             delta="▲ naik" if g > 0 else "▼ turun", delta_baik=g > 0)
with k3:
    ui.kartu("Okupansi 2025", ">110%", "seluruh koridor", "S04", delta="⚠ melebihi kapasitas", delta_baik=False)
with k4:
    ui.kartu("Tarif umum / khusus", "Rp5.000 / Rp1.000", "khusus: pelajar, buruh, lansia, veteran, difabel", "S11")

st.write("")
c1, c2 = st.columns([1.1, 1])
with c1:
    with st.container(border=True):
        st.subheader("Penumpang per Tahun (semua koridor)")
        full = tj[tj.status == "resmi"]
        gap = pd.DataFrame({"tahun": [2018, 2019], "penumpang": [None, None], "catatan": ["", ""]})
        full = pd.concat([full, gap]).sort_values("tahun")
        part = tj[tj.status == "parsial"]
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=full.tahun, y=full.penumpang, mode="lines+markers", name="Setahun penuh",
                                 line=dict(color=ui.BIRU, width=2), marker=dict(size=9),
                                 customdata=full.catatan.fillna(""),
                                 hovertemplate="%{x}: %{y:,.0f}<br>%{customdata}<extra></extra>", connectgaps=False))
        fig.add_trace(go.Scatter(x=part.tahun, y=part.penumpang, mode="markers", name="Parsial (Jan–Agu 2023)",
                                 marker=dict(size=11, color="white", line=dict(color=ui.BIRU, width=2)),
                                 hovertemplate="%{x} (Jan–Agu): %{y:,.0f}<extra></extra>"))
        for r in full.itertuples():
            if r.tahun in (2017, 2020, 2025) and pd.notna(r.penumpang):
                fig.add_annotation(x=r.tahun, y=r.penumpang, text=ui.singkat(r.penumpang), yshift=16, showarrow=False,
                                   font=dict(color=ui.TEKS2))
        fig.add_vrect(x0=2017.6, x1=2019.4, fillcolor="#eef1f5", line_width=0, annotation_text="data belum ada",
                      annotation_position="top left", annotation_font_color=ui.TEKS2)
        fig.update_layout(yaxis_title="penumpang", xaxis=dict(dtick=1, tickformat="d"), legend=dict(y=1.08))
        ui.chart(fig, 340)
        ui.sumber_note("S10;S09")
with c2:
    with st.container(border=True):
        st.subheader("Penumpang per Koridor: 2024 vs 2025")
        kf = kf.sort_values("penumpang_2025")
        kf["tumbuh"] = (kf.penumpang_2025 / kf.penumpang_2024 - 1) * 100
        fig = go.Figure()
        fig.add_trace(go.Bar(y=kf.koridor, x=kf.penumpang_2024, name="2024", orientation="h",
                             marker_color="#9dc8f7", marker_cornerradius=4,
                             hovertemplate="%{y} 2024: %{x:,.0f}<extra></extra>"))
        fig.add_trace(go.Bar(y=kf.koridor, x=kf.penumpang_2025, name="2025", orientation="h",
                             marker_color=ui.BIRU, marker_cornerradius=4, customdata=kf.tumbuh,
                             hovertemplate="%{y} 2025: %{x:,.0f}<br>Tumbuh %{customdata:.1f}%<extra></extra>"))
        fig.update_layout(barmode="group", bargap=0.25, bargroupgap=0.08, xaxis_title="penumpang", legend=dict(y=1.06))
        ui.chart(fig, 340)
        ui.sumber_note("S09")

with st.container(border=True):
    st.subheader("Beban per Bus: Penumpang per Bus per Hari (2025)")
    st.caption("Proksi tingkat kepadatan = penumpang setahun ÷ jumlah armada ÷ 365. Semakin tinggi, semakin mendesak penambahan armada.")
    kf["per_bus"] = kf.penumpang_2025 / kf.armada / 365
    kf = kf.sort_values("per_bus")
    rata = (kor.penumpang_2025.sum() / kor.armada.sum() / 365)
    warna = [ui.ORANYE if v > rata else ui.BIRU for v in kf.per_bus]
    fig = go.Figure(go.Bar(y=kf.koridor, x=kf.per_bus, orientation="h", marker_color=warna, marker_cornerradius=4,
                           text=[ui.angka(v) for v in kf.per_bus], textposition="outside",
                           customdata=kf.armada,
                           hovertemplate="%{y}<br>%{x:.0f} penumpang/bus/hari<br>%{customdata} bus<extra></extra>"))
    fig.add_vline(x=rata, line_dash="dot", line_color=ui.TEKS2,
                  annotation_text=f"rata-rata 7 koridor: {ui.angka(rata)}", annotation_position="top")
    fig.update_layout(xaxis=dict(title="penumpang per bus per hari", range=[0, kf.per_bus.max() * 1.2]))
    ui.chart(fig, 320)
    st.caption("Oranye = di atas rata-rata seluruh koridor.")
    ui.sumber_note("S09;S05", "Dihitung dari")

with st.expander("Lihat tabel data koridor"):
    st.dataframe(kor.rename(columns={"koridor": "Koridor", "nama_2024": "Nama rute (data 2024)",
                                     "lewat_kota_semarang": "Lewat Kota Semarang", "armada": "Armada",
                                     "penumpang_2024": "Penumpang 2024", "penumpang_2025": "Penumpang 2025",
                                     "sumber": "Sumber"}), hide_index=True, width="stretch")
    st.caption("Nama koridor 2024 dan 2025 di portal Satu Data berbeda; dicocokkan berdasarkan terminal awal–akhir. "
               "Armada per koridor dari data 2023 (Semarang–Bawen 28 unit, koridor lain 14 unit).")
