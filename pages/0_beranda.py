import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from lajur import data as D
from lajur import ui

ui.header("Ringkasan Transportasi Kota Semarang",
          "Data publik dari BPS, Pemprov Jateng, BLU Trans Semarang, KAI, dan Korlantas Polri")
ui.jenis("Deskriptif", "Diagnostik", "Prediktif", "Preskriptif")

ts = D.load("trans_semarang_tahunan")
tj = D.load("trans_jateng_tahunan")
kb = D.load("kendaraan")
ka = D.load("kereta_semester")
pdk = D.load("penduduk")

c1, c2, _ = st.columns([1, 1, 2])
tahun = c1.selectbox("Tahun acuan", [2026, 2025, 2024, 2023], index=1,
                     help="Kartu menampilkan data terbaru yang tersedia sampai tahun ini.")
c2.selectbox("Koridor", ["Semua"], help="Filter koridor tersedia di halaman Trans Semarang & Trans Jateng.")


def terakhir(df, col="penumpang", exclude_partial=True):
    d = df[df["tahun"] <= tahun]
    if exclude_partial and "status" in d:
        d = d[d["status"] != "parsial"]
    if d.empty:
        return None
    return d.sort_values("tahun").iloc[-1]


r_ts, r_tj, r_kb, r_ka = terakhir(ts), terakhir(tj), terakhir(kb, "total"), terakhir(ka)

st.write("")
k1, k2, k3, k4 = st.columns(4)
with k1:
    ui.kartu(f"Penumpang Trans Semarang {int(r_ts.tahun)}", ui.singkat(r_ts.penumpang),
             "± angka dibulatkan" if r_ts.status == "perkiraan" else "8 koridor + 4 feeder + 1 malam", r_ts.sumber)
with k2:
    prev = tj[(tj.tahun == r_tj.tahun - 1) & (tj.status != "parsial")]
    delta = ""
    if len(prev):
        g = (r_tj.penumpang / prev.penumpang.iloc[0] - 1) * 100
        delta = f"{'▲' if g >= 0 else '▼'} {ui.persen(abs(g))} dari {int(r_tj.tahun) - 1}"
    ui.kartu(f"Penumpang Trans Jateng {int(r_tj.tahun)}", ui.singkat(r_tj.penumpang),
             "Okupansi >110%" if r_tj.tahun == 2025 else "", r_tj.sumber, delta=delta, delta_baik=True if delta else None)
with k3:
    base = kb[kb.tahun == 2018].total.iloc[0]
    g = (r_kb.total / base - 1) * 100
    ui.kartu(f"Kendaraan bermotor ({r_kb.periode if r_kb.periode != 'Tahunan' else int(r_kb.tahun)})",
             ui.singkat(r_kb.total), r_kb.lembaga, r_kb.sumber,
             delta=f"▲ {ui.persen(g)} sejak 2018", delta_baik=False)
with k4:
    ui.kartu(f"Penumpang KA Daop 4, Semester I {int(r_ka.tahun)}", ui.singkat(r_ka.penumpang_semester_1),
             "Seluruh stasiun Daop 4 Semarang", r_ka.sumber)

st.write("")
left, right = st.columns([1.15, 1])

with left:
    with st.container(border=True):
        st.subheader("Peremajaan Armada Trans Semarang 2026")
        ui.sumber_note("S02;S03")
        total, target, baru = D.k("ts_armada_2026"), D.k("ts_target_remaja"), D.k("ts_bus_baru_2026")
        ui.progress("Target diremajakan", f"{int(target)} dari {int(total)} armada", target / total, ui.KUNING,
                    f"{ui.persen(target / total * 100)} dari total armada", f"{int(D.k('ts_bus_listrik'))} bus listrik di Koridor 1")
        st.write("")
        ui.progress("Bus baru sudah beroperasi (Agt 2026)", f"{int(baru)} dari {int(target)} target", baru / target, ui.BIRU,
                    f"{ui.persen(baru / target * 100)} target tercapai", f"{int(D.k('ts_operasi_2026'))} armada beroperasi")
        st.write("")
        st.markdown("**Armada Trans Jateng per Koridor**")
        tjk = D.load("trans_jateng_koridor").sort_values(["armada", "penumpang_2025"])
        fig = go.Figure(go.Bar(
            x=tjk.armada, y=tjk.koridor, orientation="h", marker_color=ui.BIRU,
            marker_cornerradius=4, text=tjk.armada.astype(str) + " unit", textposition="inside",
            insidetextanchor="start", textfont_color="white",
            hovertemplate="%{y}: %{x} bus<extra></extra>"))
        fig.update_layout(xaxis_title=None, yaxis_title=None, bargap=0.3, margin=dict(t=8))
        ui.chart(fig, 260)
        ui.sumber_note("S05")

with right:
    with st.container(border=True):
        st.subheader("Jumlah Kendaraan Bermotor")
        ui.sumber_note("S16;S12;S13;S14;S15")
        kbx = kb.copy()
        kbx["label"] = kbx.apply(lambda r: str(int(r.tahun)) if r.periode == "Tahunan"
                                  else r.periode.replace("April", "Apr").replace("September", "Sep"), axis=1)
        warna = [ui.BIRU if l.startswith("BPS") else ui.ORANYE for l in kbx.lembaga]
        fig = go.Figure(go.Bar(
            x=kbx.label, y=kbx.total, marker_color=warna, marker_cornerradius=4,
            text=[ui.angka(v) for v in kbx.total], textposition="outside", textfont_color=ui.TEKS,
            customdata=kbx.lembaga, showlegend=False, hovertemplate="%{x}<br>%{y:,.0f} unit<br>%{customdata}<extra></extra>"))
        fig.add_trace(go.Bar(x=[None], y=[None], marker_color=ui.BIRU, name="BPS Jateng"))
        fig.add_trace(go.Bar(x=[None], y=[None], marker_color=ui.ORANYE, name="Korlantas Polri (ERI)"))
        fig.update_layout(showlegend=True, yaxis=dict(range=[0, kbx.total.max() * 1.15], title="unit"))
        ui.chart(fig, 330)
        st.caption("Data BPS (tahunan) dan Korlantas (registrasi kendaraan, per tanggal) memakai metode berbeda — "
                   "bandingkan dengan hati-hati. Angka 2026 dibulatkan (2,07 juta).")

st.write("")
with st.container(border=True):
    st.subheader("Laju Pertumbuhan: Angkutan Umum vs Kendaraan Pribadi")
    st.caption("Indeks, 2021 = 100. Diindeks agar dua besaran berbeda skala bisa dibandingkan pada satu sumbu.")
    a = tj[tj.status == "resmi"].set_index("tahun").penumpang
    b = kb[kb.lembaga == "BPS Jateng"].set_index("tahun").total
    c = pdk.set_index("tahun").penduduk
    fig = go.Figure()
    for s, nama, w, ys in [(a, "Penumpang Trans Jateng", ui.BIRU, 0), (b, "Kendaraan bermotor (BPS)", ui.ORANYE, 9),
                           (c, "Penduduk", ui.AQUA, -9)]:
        s = s[s.index >= 2021]
        idx = s / s.loc[2021] * 100
        fig.add_trace(go.Scatter(x=idx.index, y=idx.values, name=nama, mode="lines+markers",
                                 line=dict(width=2, color=w), marker=dict(size=8),
                                 customdata=s.values,
                                 hovertemplate=nama + "<br>%{x}: indeks %{y:.0f}<br>nilai %{customdata:,.0f}<extra></extra>"))
        fig.add_annotation(x=idx.index[-1], y=idx.values[-1], text=f"{idx.values[-1]:.0f}", showarrow=False,
                           xshift=18, yshift=ys, font=dict(color=ui.TEKS2))
    fig.update_layout(yaxis_title="Indeks (2021 = 100)", xaxis=dict(dtick=1, tickformat="d"), hovermode="x unified")
    ui.chart(fig, 340)
    ui.sumber_note("S10;S09;S16;S12;S13;S17")

st.write("")
st.subheader("Temuan Utama")
rasio = 1917278 / pdk.set_index("tahun").penduduk.loc[2023] * 1000
g_kb = (1985109 / 1875781 - 1) * 100
g_pd = (pdk.set_index("tahun").penduduk.loc[2024] / pdk.set_index("tahun").penduduk.loc[2021] - 1) * 100
tjk = D.load("trans_jateng_koridor")
tjk["per_bus_hari"] = tjk.penumpang_2025 / tjk.armada / 365
top = tjk.sort_values("per_bus_hari", ascending=False).iloc[0]
subs = D.k("ts_apbd_2023") / 13_000_000
c1, c2 = st.columns(2)
with c1:
    ui.insight(f"🚗 **Kendaraan lebih banyak dari penduduk.** Pada 2023 tercatat **{ui.angka(rasio)} kendaraan per 1.000 penduduk** "
               f"(BPS). Kendaraan tumbuh {ui.persen(g_kb)} (2021→2024), penduduk hanya {ui.persen(g_pd)} pada periode yang sama.")
    ui.insight(f"🚌 **Trans Jateng melonjak hampir 3×** sejak 2021: dari 3,44 jt menjadi 10,24 jt penumpang (2025), "
               f"dengan okupansi di atas 110% — tanda permintaan melebihi kapasitas.")
with c2:
    ui.insight(f"📍 **Koridor terpadat per bus: {top.koridor}** — sekitar **{ui.angka(top.per_bus_hari)} penumpang per bus per hari** "
               f"(2025, {int(top.armada)} armada). Kandidat utama penambahan armada.")
    ui.insight(f"💰 **Subsidi Trans Semarang ± {ui.rupiah(subs)} per penumpang** (APBD 2023 Rp219 miliar ÷ ±13 juta penumpang). "
               f"Hitung skenario lain di halaman *Simulator Kebijakan*.")

# ---------------------------------------------------------------- Kesimpulan & Rekomendasi
from lajur import models as M  # noqa: E402

st.write("")
st.subheader("Kesimpulan & Rekomendasi")
st.caption("Dirangkum otomatis dari keempat jenis analitik. Klik halaman terkait di menu untuk detailnya.")

# Deskriptif
kb_bps = kb[kb.lembaga == "BPS Jateng"]
# Diagnostik
tjs = tj[tj.status == "resmi"].set_index("tahun").penumpang
g_lalu = ((tjs.loc[2024] / tjs.loc[2022]) ** 0.5 - 1) * 100
g_kini = (tjs.loc[2025] / tjs.loc[2024] - 1) * 100
a23, a25 = kb[kb.tahun == 2023].iloc[0], kb[kb.tahun == 2025].iloc[0]
cols_j = ["sepeda_motor", "mobil_penumpang", "mobil_barang", "bus"]
kontrib_motor = (a25.sepeda_motor - a23.sepeda_motor) / (a25[cols_j].sum() - a23[cols_j].sum()) * 100
# Prediktif
r_kb = M.ramal(kb_bps.tahun, kb_bps.total, 2030)
p30 = r_kb.tabel.iloc[-1]
# Preskriptif
korj = D.load("trans_jateng_koridor").copy()
korj["okupansi"] = M.okupansi_awal(korj)
n20 = 20
x, riw = M.alokasi_minimax(korj.armada.values, korj.okupansi.values, n20, 12)
korj["tambah"] = x
top_alok = korj[korj.tambah > 0].sort_values("tambah", ascending=False).head(3)
kec = D.kecamatan().copy()
kec["titik_macet_2km"] = M.hitung_titik_sekitar(kec, D.load("titik_peta").query("kategori == 'Rawan macet'"), 2000)
kec["rawan_banjir"] = (kec.rawan_banjir_rob == "ya").astype(int)
kec["skor"] = M.indeks_prioritas(kec, {"kepadatan_per_km2": .3, "penduduk_per_rute": .3, "koridor_utama": .2,
                                       "titik_macet_2km": .15, "rawan_banjir": .05})
top_kec = kec.sort_values("skor", ascending=False).head(2).kecamatan.tolist()

blok = [
    ("Deskriptif", f"Kendaraan bermotor **{ui.singkat(kb_bps.total.iloc[-1])}** (BPS 2024), tumbuh ±3,8%/tahun. "
                   f"Trans Jateng mengangkut **{ui.singkat(tjs.loc[2025])}** penumpang (2025) dengan okupansi **>110%**."),
    ("Diagnostik", f"Meski tarif turun ke Rp1.000, pertumbuhan Trans Jateng melambat ke **{ui.persen(g_kini)}** "
                   f"(sebelumnya ±{ui.persen(g_lalu, 0)}/tahun) → **tertahan kapasitas**. Sepeda motor menyumbang "
                   f"**{ui.persen(kontrib_motor, 0)}** pertambahan kendaraan."),
    ("Prediktif", f"Tanpa intervensi, kendaraan bermotor diperkirakan **{ui.singkat(p30.pred)}** pada 2030 "
                  f"(interval 80%: {ui.singkat(p30.lo)}–{ui.singkat(p30.hi)}; model {r_kb.model})."),
    ("Preskriptif", f"Dengan **{n20} bus baru**, alokasi optimal: "
                    + ", ".join(f"{r.koridor} +{r.tambah}" for r in top_alok.itertuples())
                    + f" → okupansi tertinggi turun dari {ui.persen(riw[0], 0)} ke {ui.persen(riw[-1], 0)}. "
                    f"Dahulukan layanan feeder di **{' & '.join(top_kec)}**."),
]
cols = st.columns(4)
for c, (j, teks) in zip(cols, blok):
    bg, fg, ikon, tanya = ui.JENIS_ANALITIK[j]
    c.markdown(f'<div class="lj-card" style="border-top:4px solid {fg}"><div style="font-weight:750;color:{fg};font-size:.85rem">'
               f'{ikon} {j.upper()}</div><div style="font-weight:650;margin:.25rem 0 .4rem">{tanya}</div>'
               f'<div style="font-size:.9rem;line-height:1.5">{ui._md_inline(teks)}</div></div>', unsafe_allow_html=True)
