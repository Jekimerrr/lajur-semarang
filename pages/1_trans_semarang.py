import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from streamlit_folium import st_folium

from lajur import data as D
from lajur import peta, ui

ui.header("Trans Semarang", "BRT milik Pemkot Semarang (BLU UPTD Trans Semarang) — beroperasi sejak 2009")
ui.jenis("Deskriptif", "Diagnostik")

kor = D.load("trans_semarang_koridor")
semua = kor.kode.tolist()
pilih = st.multiselect("Filter koridor", semua, default=semua,
                       help="Berlaku untuk tabel koridor dan peta di halaman ini.")
if not pilih:
    st.info("Pilih minimal satu koridor.")
    st.stop()

k1, k2, k3, k4 = st.columns(4)
with k1:
    ui.kartu("Armada (Mei 2025)", ui.angka(D.k("ts_armada_2025b")), "", "S06", satuan="bus",
             delta=f"{int(D.k('ts_operasi_2026'))} beroperasi saat peremajaan (Agt 2026)")
with k2:
    ui.kartu("Rute", f"{int(D.k('ts_koridor'))} + {int(D.k('ts_feeder'))} + {int(D.k('ts_malam'))}",
             "koridor utama + feeder + layanan malam", "S06")
with k3:
    ui.kartu("Panjang jaringan", ui.angka(D.k("ts_km_koridor") + D.k("ts_km_feeder")), "285 km koridor + 125 km feeder",
             "S37", satuan="km")
with k4:
    ui.kartu("Cakupan wilayah", ui.persen(D.k("ts_cakupan"), 0), f"{ui.angka(D.k('ts_halte'))} titik henti; standar baik 90%",
             "S35", delta="▼ 18 poin di bawah standar", delta_baik=False)

st.write("")
c1, c2 = st.columns([1.2, 1])
with c1:
    with st.container(border=True):
        st.subheader("Penumpang per Tahun")
        ts = D.load("trans_semarang_tahunan")
        fig = go.Figure()
        fig.add_trace(go.Bar(x=ts.tahun.astype(str), y=ts.penumpang, marker_cornerradius=4,
                             marker_color=[ui.BIRU if s == "resmi" else "#9dc8f7" for s in ts.status],
                             text=[ui.singkat(v) + ("*" if s != "resmi" else "") for v, s in zip(ts.penumpang, ts.status)],
                             textposition="outside", customdata=ts.catatan.fillna(""),
                             hovertemplate="%{x}: %{y:,.0f} penumpang<br>%{customdata}<extra></extra>"))
        fig.update_layout(yaxis=dict(title="penumpang", range=[0, ts.penumpang.max() * 1.18]), xaxis_title=None)
        ui.chart(fig, 320)
        st.caption("\\* angka dibulatkan oleh sumber (\"11 juta\", \"13 juta\"). Data 2011–2021 belum tersedia — "
                   "ajukan permohonan ke PPID Kota Semarang.")
        ui.sumber_note("S06;S07")
with c2:
    with st.container(border=True):
        st.subheader("Komposisi Armada 2025")
        arm = D.load("trans_semarang_armada").sort_values("jumlah")
        fig = go.Figure(go.Bar(x=arm.jumlah, y=arm.kategori, orientation="h", marker_color=ui.BIRU,
                               marker_cornerradius=4, text=arm.jumlah, textposition="outside",
                               hovertemplate="%{y}: %{x} bus<extra></extra>"))
        fig.update_layout(xaxis=dict(range=[0, arm.jumlah.max() * 1.2], title="bus"))
        ui.chart(fig, 260)
        ui.sumber_note("S06")
        st.markdown(f"**Bus listrik:** {int(D.k('ts_bus_listrik'))} unit di Koridor 1 menggantikan 25 bus diesel keluaran 2015. "
                    f"Bus low deck baru berkapasitas {int(D.k('ts_kapasitas_lowdeck'))} penumpang (32 duduk + 30 berdiri).")
        ui.sumber_note("S02;S36;S37")

st.write("")
c1, c2 = st.columns([1, 1])
with c1:
    with st.container(border=True):
        st.subheader("Mengapa Angka Armada Berbeda?")
        st.caption("Setiap sumber mencatat pada waktu dan definisi yang berbeda. LAJUR menampilkan semuanya lengkap dengan tanggal.")
        rows = []
        for key in ["ts_armada_2025a", "ts_armada_2025b", "ts_armada_2026", "ts_operasi_2026"]:
            r = D.k_row(key)
            rows.append({"Periode": r.periode, "Angka": int(r.nilai), "Keterangan": r.indikator,
                         "Sumber": D.sumber_label(r.sumber)})
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
with c2:
    with st.container(border=True):
        st.subheader("Tarif & Keuangan")
        a, b = st.columns(2)
        a.metric("Tarif umum", ui.rupiah(D.k("ts_tarif_umum")), "non-tunai Rp3.500", delta_color="off", delta_arrow="off")
        b.metric("Tarif khusus", ui.rupiah(D.k("ts_tarif_khusus")), "pelajar, lansia, difabel", delta_color="off", delta_arrow="off")
        subs = D.k("ts_apbd_2023") / 13_000_000
        biaya = D.k("ts_biaya_2023") / 13_000_000
        fbr = D.k("ts_target_pendapatan_2024") / D.k("ts_biaya_2024") * 100
        a.metric("Biaya / penumpang 2023", ui.rupiah(biaya), help="Biaya operasional Rp250 miliar ÷ ±13 juta penumpang")
        b.metric("Subsidi APBD / penumpang 2023", ui.rupiah(subs), help="APBD Rp219 miliar ÷ ±13 juta penumpang")
        st.metric("Farebox ratio (target pendapatan ÷ anggaran 2024)", ui.persen(fbr, 0),
                  help="Porsi biaya operasi yang ditutup dari tiket. Sisanya disubsidi.")
        ui.sumber_note("S06;S07;S33", "Dihitung dari")

st.write("")
with st.container(border=True):
    st.subheader("Daftar Koridor & Feeder")
    tab = kor[kor.kode.isin(pilih)][["kode", "jenis", "asal", "tujuan", "lintasan_utama", "jam_operasi", "tahun_buka", "armada"]]
    tab = tab.rename(columns={"kode": "Kode", "jenis": "Jenis", "asal": "Asal", "tujuan": "Tujuan",
                              "lintasan_utama": "Melewati", "jam_operasi": "Jam operasi",
                              "tahun_buka": "Mulai", "armada": "Armada"})
    st.dataframe(tab, hide_index=True, width="stretch",
                 column_config={"Mulai": st.column_config.NumberColumn(format="%d")})
    st.caption("Penumpang per koridor 2024 baru tersedia untuk Koridor I: 2.598.855 orang (peringkat pertama).")
    ui.sumber_note("S08;S38;S06;S02")

with st.container(border=True):
    st.subheader("Peta Jalur Koridor (skematik)")
    st.caption("Garis menghubungkan titik penting di deskripsi rute — bukan geometri jalan sebenarnya. "
               "Ganti dengan data GTFS/OpenStreetMap untuk versi produksi.")
    m = peta.peta_dasar(12)
    peta.tambah_rute(m, [k for k in pilih if k.startswith("K")])
    peta.tambah_titik(m, ["Terminal", "Stasiun"])
    peta.selesai(m, measure=False)
    st_folium(m, height=480, use_container_width=True, returned_objects=[])
    ui.sumber_note("S08;X00")
