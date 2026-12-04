import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from scipy import stats

from lajur import data as D
from lajur import models as M
from lajur import ui

ui.header("Analitik Diagnostik", "Mencari tahu MENGAPA angka-angka di dashboard terjadi — dengan uji statistik, bukan hanya narasi")
ui.jenis("Diagnostik")

tab1, tab2, tab3 = st.tabs(["① Apa yang menahan pertumbuhan Trans Jateng?",
                            "② Faktor apa yang saling terkait di kecamatan?",
                            "③ Kendaraan apa yang mendorong pertumbuhan?"])

# =====================================================================================
with tab1:
    st.markdown(
        "**Pertanyaan:** Tarif khusus Rp1.000 berlaku efektif 15 Mei 2025 dan okupansi 2025 menembus 110%. "
        "Apakah jumlah penumpang 2025 tumbuh **lebih cepat** dari tren sebelumnya, atau justru **tertahan**?\n\n"
        "**Metode:** analisis kontrafaktual. Model tren dilatih hanya dengan data *sebelum* kebijakan, lalu "
        "dibandingkan dengan angka aktual 2025.")
    tj = D.load("trans_jateng_tahunan")
    full = tj[tj.status == "resmi"]
    c1, c2 = st.columns([1, 2])
    mulai = c1.selectbox("Data latih mulai", [2020, 2021], index=0,
                         help="2020 termasuk tahun pandemi; 2021 = awal pemulihan. Data 2023 parsial tidak dipakai.")
    model = c2.radio("Bentuk tren", ["Linear", "Eksponensial"], horizontal=True)
    latih = full[(full.tahun >= mulai) & (full.tahun <= 2024)]
    h = M.ramal(latih.tahun, latih.penumpang, 2025, model)
    kf = h.tabel.iloc[-1]
    aktual = float(full[full.tahun == 2025].penumpang.iloc[0])
    selisih = aktual - kf.pred
    dalam = kf.lo <= aktual <= kf.hi

    a, b, c, d = st.columns(4)
    with a:
        ui.kartu("Aktual 2025", ui.singkat(aktual), "penumpang", "S09")
    with b:
        ui.kartu("Kontrafaktual (tren tanpa kebijakan)", ui.singkat(kf.pred),
                 f"interval 80%: {ui.singkat(kf.lo)} – {ui.singkat(kf.hi)}")
    with c:
        ui.kartu("Selisih aktual − tren", ("+" if selisih >= 0 else "−") + ui.singkat(abs(selisih)),
                 ui.persen(selisih / kf.pred * 100) + " dari tren", delta_baik=selisih >= 0,
                 delta="▲ di atas tren" if selisih >= 0 else "▼ di bawah tren")
    with d:
        g_lalu = ((full.set_index("tahun").penumpang.loc[2024] / full.set_index("tahun").penumpang.loc[2022]) ** 0.5 - 1) * 100
        g_kini = (aktual / full.set_index("tahun").penumpang.loc[2024] - 1) * 100
        ui.kartu("Laju tumbuh", f"{ui.persen(g_kini)} vs {ui.persen(g_lalu)}", "2024→2025 vs rata-rata 2022→2024", "S09;S10")

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=h.tabel.tahun, y=h.tabel.hi, mode="lines", line=dict(width=0), showlegend=False, hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=h.tabel.tahun, y=h.tabel.lo, mode="lines", line=dict(width=0), fill="tonexty",
                             fillcolor="rgba(37,125,224,0.14)", name="Interval 80% tren", hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=h.tabel.tahun, y=h.tabel.pred, mode="lines", line=dict(color=ui.BIRU, dash="dash", width=2),
                             name="Tren sebelum kebijakan", hovertemplate="%{x}: tren %{y:,.0f}<extra></extra>"))
    fig.add_trace(go.Scatter(x=latih.tahun, y=latih.penumpang, mode="markers", name="Data latih",
                             marker=dict(size=10, color=ui.BIRU, line=dict(color="white", width=2)),
                             hovertemplate="%{x}: %{y:,.0f}<extra></extra>"))
    fig.add_trace(go.Scatter(x=[2025], y=[aktual], mode="markers", name="Aktual 2025 (setelah kebijakan)",
                             marker=dict(size=14, color=ui.ORANYE, symbol="diamond", line=dict(color="white", width=2)),
                             hovertemplate="2025 aktual: %{y:,.0f}<extra></extra>"))
    fig.add_vline(x=2024.5, line_dash="dot", line_color=ui.TEKS2, annotation_text="tarif Rp1.000 (Mei 2025)",
                  annotation_position="top left")
    fig.update_layout(xaxis=dict(dtick=1, tickformat="d"), yaxis=dict(title="penumpang", rangemode="tozero"),
                      legend=dict(y=1.12))
    ui.chart(fig, 360)
    ui.sumber_note("S10;S09;S11;S04")

    ui.insight(
        f"**Diagnosis:** penumpang 2025 berada **{'di bawah' if selisih < 0 else 'di atas'} tren** sebelum kebijakan "
        f"({ui.persen(selisih / kf.pred * 100)}) dan laju tumbuhnya melambat dari ±{ui.persen(g_lalu, 0)}/tahun menjadi "
        f"{ui.persen(g_kini)}. {'Selisihnya masih di dalam interval 80%, jadi belum bisa disebut signifikan. ' if dalam else ''}"
        "Padahal okupansi justru naik di atas 110%. Penjelasan yang paling cocok dengan data: **permintaan ada, tetapi "
        "tertahan kapasitas**. Data armada terakhir (2023) mencatat 14 bus per koridor (28 untuk Semarang–Bawen); bila "
        "armada tidak bertambah sebanding, bus makin penuh tanpa bisa mengangkut lebih banyak orang. "
        "Verifikasi dengan data armada 2025 dari Balai Transportasi Jateng.")

    st.divider()
    st.markdown("**Uji pendukung:** apakah koridor yang sudah padat di 2024 tumbuh lebih lambat (tanda jenuh) atau lebih cepat?")
    k = D.load("trans_jateng_koridor").copy()
    k["tumbuh"] = (k.penumpang_2025 / k.penumpang_2024 - 1) * 100
    k["beban_2024"] = k.penumpang_2024 / k.armada / 365
    rho, p = stats.spearmanr(k.beban_2024, k.tumbuh)
    a, b = st.columns([1.4, 1])
    with a:
        fig = go.Figure(go.Scatter(x=k.beban_2024, y=k.tumbuh, mode="markers+text", text=k.koridor,
                                   textposition="top center", textfont=dict(size=11, color=ui.TEKS2),
                                   marker=dict(size=12, color=ui.BIRU, line=dict(color="white", width=2)),
                                   hovertemplate="<b>%{text}</b><br>%{x:.0f} pnp/bus/hari (2024)<br>tumbuh %{y:.1f}%<extra></extra>"))
        sl, ic = np.polyfit(k.beban_2024, k.tumbuh, 1)
        xs = np.linspace(k.beban_2024.min(), k.beban_2024.max(), 20)
        fig.add_trace(go.Scatter(x=xs, y=ic + sl * xs, mode="lines", line=dict(color=ui.ABU, dash="dot", width=2),
                                 hoverinfo="skip", showlegend=False))
        fig.update_layout(xaxis=dict(title="beban 2024 (penumpang per bus per hari)",
                                     range=[k.beban_2024.min() - 25, k.beban_2024.max() + 35]),
                          yaxis_title="pertumbuhan 2024→2025 (%)", showlegend=False)
        ui.chart(fig, 340)
    with b:
        ui.kartu("Korelasi Spearman (ρ)", f"{rho:.2f}", f"p-value = {p:.3f} · n = {len(k)} koridor", "S09;S05")
        st.write("")
        ui.insight(
            f"Korelasinya **{'positif' if rho > 0 else 'negatif'}**{' dan signifikan pada α = 5%' if p < 0.05 else ''}: "
            + ("koridor yang sudah padat justru tumbuh **lebih cepat**. Permintaan terkonsentrasi di koridor kuat "
               "(Semarang–Kendal, Solo–Wonogiri), jadi tambahan armada paling berdampak di sana — lihat halaman "
               "*Optimasi Armada*." if rho > 0 else "koridor padat tumbuh lebih lambat, tanda kejenuhan kapasitas."))
        st.caption("Catatan: n kecil (7 koridor) dan data tahunan, jadi hasil ini adalah indikasi, bukan bukti sebab-akibat.")

# =====================================================================================
with tab2:
    st.markdown("**Pertanyaan:** apakah layanan bus sudah mengikuti di mana orang tinggal? Faktor apa yang berjalan bersama?\n\n"
                "**Metode:** matriks korelasi Spearman antar-fitur 16 kecamatan + uji signifikansi.")
    kec = D.kecamatan().copy()
    titik = D.load("titik_peta")
    kec["titik_macet_2km"] = M.hitung_titik_sekitar(kec, titik[titik.kategori == "Rawan macet"], 2000)
    kec["rawan_banjir"] = (kec.rawan_banjir_rob == "ya").astype(int)
    fitur = {"penduduk": "Penduduk", "kepadatan_per_km2": "Kepadatan", "koridor_utama": "Koridor utama",
             "feeder_malam": "Feeder/malam", "penduduk_per_rute": "Penduduk per rute",
             "titik_macet_2km": "Titik macet ≤2 km", "rawan_banjir": "Rawan banjir/rob"}
    X = kec[list(fitur)].rename(columns=fitur)
    rho = X.corr(method="spearman")
    pv = pd.DataFrame(np.ones_like(rho), index=rho.index, columns=rho.columns)
    for i in rho.index:
        for j in rho.columns:
            if i != j:
                pv.loc[i, j] = stats.spearmanr(X[i], X[j]).pvalue
    teks = [[f"{rho.loc[i, j]:.2f}{'*' if pv.loc[i, j] < 0.05 and i != j else ''}" for j in rho.columns] for i in rho.index]
    a, b = st.columns([1.3, 1])
    with a:
        fig = go.Figure(go.Heatmap(z=rho.values, x=rho.columns, y=rho.index, zmin=-1, zmax=1,
                                   colorscale=[[0, "#ec4647"], [0.5, "#efefef"], [1, "#257de0"]],
                                   text=teks, texttemplate="%{text}", textfont=dict(size=12),
                                   colorbar=dict(title="ρ", thickness=12),
                                   hovertemplate="%{y} × %{x}<br>ρ = %{z:.2f}<extra></extra>"))
        fig.update_layout(yaxis=dict(autorange="reversed"), xaxis=dict(tickangle=-35))
        ui.chart(fig, 440)
        st.caption("Biru = bergerak searah, merah = berlawanan arah. * = signifikan pada α = 5% (n = 16).")
    with b:
        pasangan = []
        cols = list(rho.columns)
        for i in range(len(cols)):
            for j in range(i + 1, len(cols)):
                pasangan.append((cols[i], cols[j], rho.iloc[i, j], pv.iloc[i, j]))
        top = sorted(pasangan, key=lambda x: -abs(x[2]))[:5]
        st.markdown("**Hubungan terkuat**")
        st.dataframe(pd.DataFrame([{"Faktor A": a_, "Faktor B": b_, "ρ": round(r, 2), "p-value": "<0,001" if p_ < 0.001 else ui.angka(p_, 3),
                                    "Signifikan": "✔" if p_ < 0.05 else ""} for a_, b_, r, p_ in top]),
                     hide_index=True, width="stretch")
        r_kp = rho.loc["Kepadatan", "Koridor utama"]
        r_pk = rho.loc["Penduduk", "Koridor utama"]
        ui.insight(f"**Kepadatan × koridor utama: ρ = {r_kp:.2f}** · **Penduduk × koridor utama: ρ = {r_pk:.2f}**. "
                   + ("Koridor utama memang cenderung melewati kawasan padat (pusat kota), "
                      if r_kp > 0.3 else "Jumlah koridor utama belum mengikuti kepadatan penduduk, ")
                   + (("tetapi **tidak mengikuti jumlah penduduk total"
                       + (" — bahkan cenderung berlawanan" if r_pk < 0 else "") + "**. Kecamatan pinggiran yang besar "
                       "(mis. Tembalang, Pedurungan) jadi menanggung **penduduk per rute** tertinggi — inilah sumber "
                       "kesenjangan layanan.") if r_pk < 0.3 else "dan juga mengikuti jumlah penduduk."))
    ui.sumber_note("S18;S08;X00", "Data")

# =====================================================================================
with tab3:
    st.markdown("**Pertanyaan:** jenis kendaraan apa yang paling menyumbang pertambahan kendaraan di Semarang?\n\n"
                "**Metode:** dekomposisi kontribusi pertumbuhan per jenis kendaraan.")
    kb = D.load("kendaraan")
    a0 = kb[kb.tahun == 2023].iloc[0]
    a1 = kb[kb.tahun == 2025].iloc[0]
    jenis = [("sepeda_motor", "Sepeda motor"), ("mobil_penumpang", "Mobil penumpang"),
             ("mobil_barang", "Mobil barang/truk"), ("bus", "Bus")]
    rows = []
    for col, nama in jenis:
        d = a1[col] - a0[col]
        rows.append({"Jenis": nama, "2023 (BPS)": int(a0[col]), "Apr 2025 (Korlantas)": int(a1[col]),
                     "Pertambahan": int(d), "Tumbuh (%)": d / a0[col] * 100})
    dec = pd.DataFrame(rows)
    tot = dec["Pertambahan"].sum()
    dec["Kontribusi (%)"] = dec["Pertambahan"] / tot * 100
    a, b = st.columns([1.2, 1])
    with a:
        fig = go.Figure(go.Waterfall(
            x=["2023"] + dec.Jenis.tolist() + ["Apr 2025"],
            y=[a0[[c for c, _ in jenis]].sum()] + dec.Pertambahan.tolist() + [0],
            measure=["absolute"] + ["relative"] * len(dec) + ["total"],
            increasing=dict(marker=dict(color=ui.ORANYE)), decreasing=dict(marker=dict(color=ui.AQUA)),
            totals=dict(marker=dict(color=ui.BIRU)), connector=dict(line=dict(color=ui.GRID)),
            text=[ui.singkat(a0[[c for c, _ in jenis]].sum())] + [("+" if v >= 0 else "") + ui.angka(v) for v in dec.Pertambahan]
                 + [ui.singkat(a1[[c for c, _ in jenis]].sum())],
            textposition="outside", hovertemplate="%{x}: %{y:,.0f}<extra></extra>"))
        lo = a0[[c for c, _ in jenis]].sum() * 0.97
        fig.update_layout(yaxis=dict(range=[lo, a1[[c for c, _ in jenis]].sum() * 1.01], title="unit"))
        ui.chart(fig, 360)
        st.caption("Sumbu-y tidak dimulai dari nol agar perubahan terlihat. Kendaraan khusus tidak dihitung (tidak ada di data BPS).")
    with b:
        show = dec.copy()
        for c in ["2023 (BPS)", "Apr 2025 (Korlantas)", "Pertambahan"]:
            show[c] = show[c].map(ui.angka)
        show["Tumbuh (%)"] = show["Tumbuh (%)"].map(lambda v: ui.persen(v))
        show["Kontribusi (%)"] = show["Kontribusi (%)"].map(lambda v: ui.persen(v))
        st.dataframe(show, hide_index=True, width="stretch")
        m = dec.set_index("Jenis")
        ui.insight(f"**Sepeda motor menyumbang {ui.persen(m.loc['Sepeda motor', 'Kontribusi (%)'], 0)} pertambahan kendaraan**, "
                   f"sedangkan mobil penumpang tumbuh {ui.persen(m.loc['Mobil penumpang', 'Tumbuh (%)'])}. "
                   "Artinya pesaing utama bus di Semarang adalah **motor**, bukan mobil — kebijakan harus membuat bus "
                   "lebih cepat & murah daripada motor (jalur khusus, feeder ke permukiman, tarif terintegrasi).")
    st.warning("Perbandingan BPS (2023) dan Korlantas (Apr 2025) memakai metode pencatatan berbeda. Gunakan sebagai indikasi; "
               "ganti dengan data BPS 2025 per jenis begitu terbit.", icon="⚠️")
    ui.sumber_note("S12;S14")
