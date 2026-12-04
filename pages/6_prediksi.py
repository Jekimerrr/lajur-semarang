import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from lajur import data as D
from lajur import models as M
from lajur import ui

ui.header("Prediksi (Machine Learning)",
          "Peramalan tren tahunan dengan pemilihan model otomatis berbasis validasi silang (LOOCV)")
ui.jenis("Prediktif")

kb = D.load("kendaraan")
tj = D.load("trans_jateng_tahunan")
ka = D.load("kereta_semester")
pdk = D.load("penduduk")

SERI = {
    "Kendaraan bermotor (BPS)": (kb[kb.lembaga == "BPS Jateng"][["tahun", "total"]].values, "unit", "S16;S12;S13"),
    "Kendaraan bermotor (BPS + Korlantas)": (kb[["tahun", "total"]].values, "unit", "S16;S12;S13;S14;S15"),
    "Penumpang Trans Jateng (7 koridor)": (tj[tj.status == "resmi"][["tahun", "penumpang"]].values, "penumpang", "S10;S09"),
    "Penumpang KA Daop 4 (Semester I)": (ka[["tahun", "penumpang_semester_1"]].values, "penumpang", "S23;S24"),
    "Penduduk Kota Semarang": (pdk[["tahun", "penduduk"]].values, "jiwa", "S17"),
}

c1, c2, c3 = st.columns([2, 1, 1])
nama = c1.selectbox("Indikator", list(SERI))
arr, satuan, src = SERI[nama]
th_all = arr[:, 0].astype(int)
mulai_opsi = sorted(set(th_all))
default_mulai = 2021 if "Trans Jateng" in nama else mulai_opsi[0]
mulai = c2.selectbox("Data mulai tahun", [t for t in mulai_opsi if (th_all >= t).sum() >= 3],
                     index=[t for t in mulai_opsi if (th_all >= t).sum() >= 3].index(default_mulai)
                     if default_mulai in mulai_opsi else 0,
                     help="Untuk Trans Jateng, data sebelum 2021 terdistorsi pandemi.")
sampai = c3.slider("Ramal sampai", int(th_all.max()) + 1, 2032, 2030)
pilihan_model = st.radio("Model", ["Otomatis (MAPE LOOCV terkecil)"] + list(M.MODEL_INFO), horizontal=True)

mask = arr[:, 0] >= mulai
t, y = arr[mask, 0], arr[mask, 1].astype(float)
hasil = M.ramal(t, y, sampai, None if pilihan_model.startswith("Otomatis") else pilihan_model)
tab = hasil.tabel

k1, k2, k3, k4 = st.columns(4)
with k1:
    ui.kartu("Model terpilih", hasil.model, M.MODEL_INFO[hasil.model].split("—")[0])
with k2:
    ui.kartu(f"Prediksi {sampai}", ui.singkat(tab.pred.iloc[-1]),
             f"interval 80%: {ui.singkat(tab.lo.iloc[-1])} – {ui.singkat(tab.hi.iloc[-1])}")
with k3:
    ui.kartu("Pertumbuhan tersirat", ui.persen(hasil.pertumbuhan_tahunan), f"per tahun, {int(t.max())}→{sampai}")
with k4:
    ui.kartu("Galat validasi (MAPE LOOCV)", ui.persen(hasil.loocv_mape) if not np.isnan(hasil.loocv_mape) else "n/a",
             f"R² = {hasil.r2:.3f} · n = {len(t)} titik data")

st.write("")
with st.container(border=True):
    st.subheader(f"{nama}: data aktual & prediksi")
    fut = tab[tab.tahun >= t.max()]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=list(fut.tahun) + list(fut.tahun[::-1]), y=list(fut.hi) + list(fut.lo[::-1]),
                             fill="toself", fillcolor="rgba(37,125,224,0.14)", line=dict(width=0), mode="lines",
                             name="Interval prediksi 80%", hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=tab.tahun, y=tab.pred, mode="lines", line=dict(color=ui.BIRU, width=2, dash="dash"),
                             name=f"Model {hasil.model}", customdata=tab[["lo", "hi"]].values,
                             hovertemplate="%{x}: prediksi %{y:,.0f}<br>80%: %{customdata[0]:,.0f} – %{customdata[1]:,.0f}<extra></extra>"))
    fig.add_trace(go.Scatter(x=t, y=y, mode="markers", marker=dict(size=10, color=ui.ORANYE, line=dict(color="white", width=2)),
                             name="Data aktual", hovertemplate="%{x}: %{y:,.0f} (aktual)<extra></extra>"))
    excl = arr[~mask]
    if len(excl):
        fig.add_trace(go.Scatter(x=excl[:, 0], y=excl[:, 1], mode="markers", name="Tidak dipakai melatih model",
                                 marker=dict(size=9, color="white", line=dict(color=ui.ABU, width=2)),
                                 hovertemplate="%{x}: %{y:,.0f} (dikecualikan)<extra></extra>"))
    fig.update_layout(yaxis=dict(title=satuan, rangemode="tozero"), xaxis=dict(dtick=1, tickformat="d"), legend=dict(y=1.1))
    ui.chart(fig, 400)
    ui.sumber_note(src, "Data latih")

c1, c2 = st.columns([1, 1])
with c1:
    with st.container(border=True):
        st.subheader("Perbandingan Model")
        b = hasil.banding.copy()
        b["Dipilih"] = b.Model.eq(hasil.model).map({True: "✔", False: ""})
        b["MAPE LOOCV (%)"] = b["MAPE LOOCV (%)"].map(lambda v: "– (data kurang)" if pd.isna(v) else ui.angka(v, 2))
        b["R²"] = b["R²"].map(lambda v: ui.angka(v, 3))
        st.dataframe(b, hide_index=True, width="stretch")
        st.caption("MAPE LOOCV: setiap titik data disembunyikan bergantian, model dilatih ulang tanpa titik itu, lalu "
                   "galat prediksinya dirata-rata. Lebih kecil = lebih baik memprediksi data yang belum terlihat. "
                   "R² tinggi saja tidak cukup karena bisa overfit.")
with c2:
    with st.container(border=True):
        st.subheader("Tabel Prediksi")
        out = tab[tab.tahun > t.max()].copy()
        show = out.assign(**{c: out[c].round() for c in ["pred", "lo", "hi"]}).rename(
            columns={"tahun": "Tahun", "pred": "Prediksi", "lo": "Batas bawah 80%", "hi": "Batas atas 80%"})
        tampil = show.copy()
        for c in ["Prediksi", "Batas bawah 80%", "Batas atas 80%"]:
            tampil[c] = tampil[c].map(ui.angka)
        tampil["Tahun"] = tampil["Tahun"].astype(str)
        st.dataframe(tampil, hide_index=True, width="stretch")
        st.download_button("Unduh prediksi (CSV)", show.to_csv(index=False).encode(), file_name="lajur_prediksi.csv",
                           mime="text/csv")

st.warning("**Batasan:** deret publik hanya berisi 3–7 titik data per indikator, jadi prediksi ini bersifat indikatif. "
           "Interval prediksi yang lebar adalah gambaran jujur dari ketidakpastian. Tambahkan data bulanan "
           "(misalnya data tap-in tiket atau registrasi Samsat) untuk model yang lebih kuat seperti SARIMA/Prophet.",
           icon="⚠️")
with st.expander("Metodologi"):
    st.markdown(
        "1. **Model kandidat** — " + "; ".join(f"**{k}**: {v}" for k, v in M.MODEL_INFO.items()) + "\n"
        "2. **Estimasi** — Ordinary Least Squares (statsmodels). Model eksponensial dilatih pada ln(y) lalu ditransformasi balik.\n"
        "3. **Pemilihan model** — Leave-One-Out Cross Validation dengan metrik MAPE.\n"
        "4. **Ketidakpastian** — interval prediksi 80% dari distribusi t (memperhitungkan galat parameter + galat observasi).\n"
        "5. **Kualitas data** — data parsial (Trans Jateng Jan–Agu 2023) tidak dipakai; data Korlantas dan BPS dapat dipisah."
    )
