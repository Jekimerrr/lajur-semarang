import plotly.graph_objects as go
import streamlit as st
from streamlit_folium import st_folium
import folium

from lajur import data as D
from lajur import models as M
from lajur import peta, ui

ui.header("Prioritas Wilayah (Machine Learning)",
          "Segmentasi 16 kecamatan dengan K-Means + Indeks Prioritas Layanan untuk menentukan di mana bus paling dibutuhkan")
ui.jenis("Eksploratif", "Preskriptif")

kec = D.kecamatan().copy()
titik = D.load("titik_peta")
kec["titik_macet_2km"] = M.hitung_titik_sekitar(kec, titik[titik.kategori == "Rawan macet"], 2000)
kec["rawan_banjir"] = (kec.rawan_banjir_rob == "ya").astype(int)

tab1, tab2 = st.tabs(["① Indeks Prioritas Layanan", "② Segmentasi K-Means"])

with tab1:
    st.markdown("Atur bobot sesuai kebijakan. Skor 0–100: semakin tinggi, semakin perlu tambahan layanan bus.")
    c = st.columns(5)
    bobot = {
        "kepadatan_per_km2": c[0].slider("Kepadatan penduduk", 0.0, 1.0, 0.30, 0.05),
        "penduduk_per_rute": c[1].slider("Penduduk per rute", 0.0, 1.0, 0.30, 0.05),
        "koridor_utama": c[2].slider("Minim koridor utama", 0.0, 1.0, 0.20, 0.05),
        "titik_macet_2km": c[3].slider("Titik macet ≤2 km", 0.0, 1.0, 0.15, 0.05),
        "rawan_banjir": c[4].slider("Rawan banjir/rob", 0.0, 1.0, 0.05, 0.05),
    }
    kec["skor"] = M.indeks_prioritas(kec, bobot)
    d = kec.sort_values("skor")
    top3 = d.tail(3)[::-1]
    a, b = st.columns([1.2, 1])
    with a:
        with st.container(border=True):
            st.subheader("Peringkat Kecamatan")
            warna = [ui.ORANYE if v >= d.skor.quantile(0.75) else ui.BIRU for v in d.skor]
            fig = go.Figure(go.Bar(y=d.kecamatan, x=d.skor, orientation="h", marker_color=warna, marker_cornerradius=4,
                                   text=[f"{v:.0f}" for v in d.skor], textposition="outside",
                                   customdata=d[["penduduk", "koridor_utama", "layanan"]].values,
                                   hovertemplate="<b>%{y}</b><br>Skor %{x:.1f}<br>Penduduk %{customdata[0]:,.0f}"
                                                 "<br>Koridor utama: %{customdata[1]}<br>Layanan: %{customdata[2]}<extra></extra>"))
            fig.update_layout(xaxis=dict(range=[0, 110], title="skor prioritas"), yaxis=dict(dtick=1))
            ui.chart(fig, 520)
            st.caption("Oranye = kuartil teratas (25% kecamatan paling prioritas).")
    with b:
        with st.container(border=True):
            st.subheader("Rekomendasi Otomatis")
            for r in top3.itertuples():
                ui.insight(f"**{r.kecamatan}** — skor {r.skor:.0f}. Penduduk ±{ui.angka(r.penduduk)} jiwa, "
                           f"kepadatan {ui.angka(r.kepadatan_per_km2)}/km², dilintasi {r.koridor_utama} koridor utama; layanan: "
                           f"{r.layanan or 'belum ada'}. {r.titik_macet_2km} titik rawan macet dalam radius 2 km.")
            st.caption("Rekomendasi bersifat penyaringan awal. Validasi dengan data halte, survei O-D, dan kondisi jalan.")
        m = peta.peta_dasar(11)
        for r in kec.itertuples():
            folium.CircleMarker((r.lat, r.lon), radius=6 + r.skor / 6, color=ui.NAVY, weight=1, fill=True,
                                fill_color=ui.ORANYE if r.skor >= kec.skor.quantile(0.75) else ui.BIRU, fill_opacity=0.6,
                                tooltip=f"{r.kecamatan}: skor {r.skor:.0f}").add_to(m)
        peta.tambah_rute(m, None, tampil=True)
        peta.selesai(m, measure=False)
        st_folium(m, height=330, use_container_width=True, returned_objects=[])

    with st.expander("Lihat data kecamatan"):
        cols = ["kecamatan", "penduduk", "luas_km2", "kepadatan_per_km2", "koridor_utama", "feeder_malam", "layanan",
                "penduduk_per_rute", "titik_macet_2km", "rawan_banjir_rob", "skor"]
        st.dataframe(kec[cols].sort_values("skor", ascending=False), hide_index=True, width="stretch")
        st.caption("Penduduk = persentase × 1.694.743 jiwa; luas = penduduk ÷ kepadatan (Semarang Dalam Angka 2024). "
                   "Koridor per kecamatan dipetakan dari deskripsi rute (perkiraan).")
        ui.sumber_note("S18;S08;X00")

with tab2:
    c1, c2 = st.columns([1, 2])
    k = c1.slider("Jumlah segmen (k)", 2, 5, 3)
    fitur = c2.multiselect("Fitur", list(M.FITUR_SEGMEN), default=list(M.FITUR_SEGMEN),
                           format_func=lambda f: M.FITUR_SEGMEN[f])
    if len(fitur) < 2:
        st.info("Pilih minimal dua fitur.")
        st.stop()
    seg, sil, elbow, var = M.segmentasi(kec, k, fitur)
    a, b, c = st.columns(3)
    with a:
        ui.kartu("Skor silhouette", f"{sil:.2f}", "−1 s.d. 1; > 0,25 = struktur segmen cukup jelas")
    with b:
        ui.kartu("Variansi dijelaskan PCA 2D", ui.persen(var.sum() * 100), "untuk visualisasi peta segmen")
    with c:
        ui.kartu("Kecamatan prioritas tinggi", str((seg.segmen == "Prioritas tinggi").sum()), "dari 16 kecamatan")
    st.write("")
    a, b = st.columns([1.3, 1])
    warna_seg = {"Prioritas tinggi": ui.ORANYE, "Prioritas sedang": ui.KUNING, "Terlayani baik": ui.BIRU,
                 "Segmen 4": ui.AQUA, "Segmen 5": ui.UNGU}
    with a:
        with st.container(border=True):
            st.subheader("Peta Segmen (proyeksi PCA)")
            fig = go.Figure()
            for s, g in seg.groupby("segmen"):
                fig.add_trace(go.Scatter(x=g.pc1, y=g.pc2, mode="markers+text", name=s, text=g.kecamatan,
                                         textposition="top center", textfont=dict(size=11, color=ui.TEKS2),
                                         marker=dict(size=13, color=warna_seg.get(s), line=dict(color="white", width=2)),
                                         hovertemplate="<b>%{text}</b><br>" + s + "<extra></extra>"))
            fig.update_layout(xaxis_title=f"PC1 ({var[0]*100:.0f}%)", yaxis_title=f"PC2 ({var[1]*100:.0f}%)",
                              legend=dict(y=1.08))
            ui.chart(fig, 430)
    with b:
        with st.container(border=True):
            st.subheader("Profil Rata-rata Segmen")
            prof = seg.groupby("segmen")[fitur + ["penduduk"]].mean().round(1)
            prof.insert(0, "jumlah kecamatan", seg.groupby("segmen").size())
            st.dataframe(prof.rename(columns=M.FITUR_SEGMEN), width="stretch")
            for s, g in seg.groupby("segmen"):
                st.markdown(f"**{s}:** " + ", ".join(g.kecamatan))
        with st.container(border=True):
            st.subheader("Memilih k (metode siku)")
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=elbow.k, y=elbow.silhouette, mode="lines+markers", name="Silhouette",
                                     line=dict(color=ui.BIRU, width=2), marker=dict(size=8)))
            fig.update_layout(yaxis_title="silhouette", xaxis=dict(dtick=1, title="k", tickformat="d"), showlegend=False)
            ui.chart(fig, 200)
    with st.expander("Metodologi"):
        st.markdown("Fitur distandarkan (z-score), lalu dikelompokkan dengan **K-Means** (scikit-learn, 20 inisialisasi). "
                    "Nama segmen diberikan otomatis berdasarkan skor kebutuhan rata-rata (kepadatan + penduduk per rute + "
                    "titik macet − jumlah koridor). PCA hanya dipakai untuk visualisasi 2D.")
