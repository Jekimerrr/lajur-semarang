import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from lajur import data as D
from lajur import models as M
from lajur import ui

ui.header("Optimasi Alokasi Armada", "Jika anggaran hanya cukup untuk N bus baru, ke koridor mana saja sebaiknya dibagi?")
ui.jenis("Preskriptif")

st.markdown(
    "**Masalah keputusan:** okupansi Trans Jateng 2025 di atas 110%, tetapi armada tambahan terbatas. "
    "Optimasi ini mencari pembagian bus yang **meminimalkan okupansi tertinggi** antar koridor (tujuan *minimax*: "
    "tidak ada koridor yang dibiarkan paling sesak), dengan batasan jumlah bus dan anggaran.")

kor = D.load("trans_jateng_koridor").copy()
biaya_bus = D.k("ts_biaya_2023") / D.k("ts_armada_2025a")

c1, c2, c3, c4 = st.columns(4)
cakupan = c1.radio("Koridor yang dioptimasi", ["Semua 7 koridor", "Hanya Kota Semarang"])
anggaran = c2.number_input("Anggaran operasi tambahan / tahun (Rp miliar)", 0.0, 200.0, 17.5, 0.5,
                           help=f"Biaya per bus ≈ {ui.rupiah(biaya_bus)}/tahun (asumsi dari biaya Trans Semarang 2023 ÷ 287 bus).")
maks = c3.number_input("Maks. tambahan per koridor", 1, 40, 12, 1, help="Batasan praktis: depo, pengemudi, ruang halte.")
target = c4.slider("Target okupansi", 60, 100, 80, 5, format="%d%%")

kor["okupansi"] = M.okupansi_awal(kor)  # dihitung terhadap seluruh sistem sebelum difilter
if cakupan.startswith("Hanya"):
    kor = kor[kor.lewat_kota_semarang == "ya"].reset_index(drop=True)
n_bus = int(anggaran * 1e9 // biaya_bus)

x, riwayat = M.alokasi_minimax(kor.armada.values, kor.okupansi.values, n_bus, maks)
kor["tambah"] = x
kor["okupansi_baru"] = kor.okupansi * kor.armada / (kor.armada + kor.tambah)
kor["perlu_target"] = M.bus_minimum_untuk_target(kor.armada.values, kor.okupansi.values, target)
# pembanding: dibagi rata
rata = np.zeros(len(kor), int)
for i in range(n_bus):
    rata[i % len(kor)] += 1
okup_rata = (kor.okupansi * kor.armada / (kor.armada + rata)).max()

a, b, c, d = st.columns(4)
with a:
    ui.kartu("Bus yang terbeli anggaran", ui.angka(sum(x)), f"dari {ui.rupiah(anggaran * 1e9)} / tahun")
with b:
    ui.kartu("Okupansi tertinggi", f"{ui.persen(riwayat[0], 0)} → {ui.persen(max(kor.okupansi_baru), 0)}",
             "sebelum → sesudah optimasi", delta_baik=max(kor.okupansi_baru) <= target,
             delta="✅ semua koridor ≤ target" if max(kor.okupansi_baru) <= target else "⚠️ masih ada koridor di atas target")
with c:
    ui.kartu("Dibanding dibagi rata", f"{ui.persen(okup_rata, 0)}", "okupansi tertinggi jika bus dibagi sama rata",
             delta=f"optimasi lebih baik {ui.angka(okup_rata - max(kor.okupansi_baru), 0)} poin", delta_baik=True)
with d:
    perlu = int(kor.perlu_target.sum())
    ui.kartu(f"Bus minimum agar semua ≤ {target}%", f"+{perlu}", f"≈ {ui.rupiah(perlu * biaya_bus)} / tahun")

st.write("")
a, b = st.columns([1.3, 1])
with a:
    with st.container(border=True):
        st.subheader("Rekomendasi Alokasi")
        d = kor.sort_values("okupansi")
        fig = go.Figure()
        fig.add_trace(go.Bar(y=d.koridor, x=d.okupansi, name="Sebelum", orientation="h", marker_color="#9dc8f7",
                             marker_cornerradius=4, hovertemplate="%{y}: %{x:.0f}% (sebelum)<extra></extra>"))
        fig.add_trace(go.Bar(y=d.koridor, x=d.okupansi_baru, name="Sesudah", orientation="h", marker_color=ui.BIRU,
                             marker_cornerradius=4, customdata=d.tambah,
                             text=[f"+{t} bus" if t else "" for t in d.tambah], textposition="outside",
                             hovertemplate="%{y}: %{x:.0f}% (sesudah, +%{customdata} bus)<extra></extra>"))
        fig.add_vline(x=target, line_dash="dot", line_color=ui.TEKS2, annotation_text=f"target {target}%",
                      annotation_position="bottom right")
        fig.update_layout(barmode="group", bargap=0.25, bargroupgap=0.08, xaxis=dict(title="okupansi estimasi (%)",
                          range=[0, max(kor.okupansi.max(), target) * 1.18]), legend=dict(y=1.08))
        ui.chart(fig, 380)
with b:
    with st.container(border=True):
        st.subheader("Rencana Keputusan")
        tab = kor.sort_values("tambah", ascending=False)[["koridor", "armada", "tambah", "okupansi", "okupansi_baru", "perlu_target"]]
        tab = tab.assign(okupansi=tab.okupansi.map(lambda v: ui.persen(v, 0)),
                         okupansi_baru=tab.okupansi_baru.map(lambda v: ui.persen(v, 0)),
                         biaya=(tab.tambah * biaya_bus).map(ui.rupiah))
        st.dataframe(tab.rename(columns={"koridor": "Koridor", "armada": "Armada kini", "tambah": "Tambah",
                                         "okupansi": "Okupansi kini", "okupansi_baru": "Okupansi baru",
                                         "perlu_target": f"Perlu utk ≤{target}%", "biaya": "Biaya/tahun"}),
                     hide_index=True, width="stretch")
        prioritas = kor.sort_values("tambah", ascending=False).head(2)
        ui.insight("**Rekomendasi:** dahulukan " + " dan ".join(
            f"**{r.koridor}** (+{r.tambah} bus)" for r in prioritas.itertuples() if r.tambah > 0)
            + ". Koridor dengan okupansi di bawah target tidak perlu tambahan pada anggaran ini.")
        st.download_button("Unduh rencana alokasi (CSV)", kor.to_csv(index=False).encode(), "lajur_alokasi_armada.csv",
                           "text/csv")

with st.container(border=True):
    st.subheader("Kurva Manfaat Marjinal: berapa bus yang 'cukup'?")
    st.caption("Okupansi tertinggi setelah setiap bus tambahan dialokasikan secara optimal. Saat kurva mendatar, "
               "tambahan bus memberi manfaat makin kecil. Kurva juga bisa berhenti turun karena batas maks. tambahan per koridor.")
    _, kurva = M.alokasi_minimax(kor.armada.values, kor.okupansi.values, max(60, n_bus), maks)
    fig = go.Figure(go.Scatter(x=list(range(len(kurva))), y=kurva, mode="lines", line=dict(color=ui.BIRU, width=2),
                               name="Okupansi tertinggi", hovertemplate="+%{x} bus → %{y:.0f}%<extra></extra>"))
    fig.add_trace(go.Scatter(x=[sum(x)], y=[riwayat[-1]], mode="markers", marker=dict(size=12, color=ui.ORANYE),
                             name="Anggaran Anda", hovertemplate="+%{x} bus → %{y:.0f}%<extra></extra>"))
    fig.add_hline(y=target, line_dash="dot", line_color=ui.TEKS2, annotation_text=f"target {target}%")
    fig.update_layout(xaxis_title="jumlah bus tambahan", yaxis_title="okupansi tertinggi (%)", legend=dict(y=1.1))
    ui.chart(fig, 300)

with st.expander("Metodologi & asumsi"):
    st.markdown(
        "- **Variabel keputusan:** jumlah bus tambahan per koridor (bilangan bulat ≥ 0).\n"
        "- **Tujuan:** minimalkan okupansi tertinggi (*minimax*).\n"
        "- **Batasan:** total bus ≤ anggaran ÷ biaya per bus; tambahan per koridor ≤ batas praktis.\n"
        "- **Model okupansi:** okupansi baru = okupansi kini × armada ÷ (armada + tambahan), permintaan dianggap tetap.\n"
        "- **Algoritma:** greedy — setiap bus diberikan ke koridor terpadat saat itu. Karena okupansi turun monoton "
        "terhadap jumlah bus, cara ini menghasilkan solusi optimal untuk tujuan minimax.\n"
        "- **Okupansi kini per koridor** diestimasi dari okupansi sistem 110% × beban per bus relatif. Ganti dengan data "
        "okupansi per koridor dari Balai Transportasi Jateng bila tersedia.")
    ui.sumber_note("S04;S09;S05;S07;S01", "Data")
