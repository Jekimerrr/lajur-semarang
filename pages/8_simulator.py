import plotly.graph_objects as go
import streamlit as st

from lajur import data as D
from lajur import ui

ui.header("Simulator Kebijakan", "Uji skenario 'bagaimana jika' — semua asumsi terlihat dan bisa diubah")
ui.jenis("Preskriptif")

tab1, tab2, tab3 = st.tabs(["🚌 Tambah armada", "🔁 Pindah moda & emisi", "💰 Tarif & subsidi"])

# ---------------------------------------------------------------- Armada
with tab1:
    kor = D.load("trans_jateng_koridor")
    c1, c2, c3, c4 = st.columns(4)
    nama = c1.selectbox("Koridor Trans Jateng", kor.koridor, index=0)
    r = kor.set_index("koridor").loc[nama]
    tambah = c2.number_input("Tambah bus", 0, 60, 6, 1)
    tumbuh = c3.slider("Pertumbuhan permintaan / tahun", 0.0, 20.0, 7.8, 0.1, format="%.1f%%",
                       help="Default 7,8% = pertumbuhan total penumpang Trans Jateng 2024→2025.")
    tahun_ke = c4.slider("Horizon (tahun dari 2025)", 0, 5, 1)
    target = st.slider("Target okupansi nyaman", 60, 100, 80, 5, format="%d%%")

    rata = kor.penumpang_2025.sum() / kor.armada.sum()
    beban = r.penumpang_2025 / r.armada
    occ0 = 110 * beban / rata  # okupansi koridor diperkirakan dari okupansi sistem (110%) × beban relatif
    demand = (1 + tumbuh / 100) ** tahun_ke
    occ1 = occ0 * demand * r.armada / (r.armada + tambah)
    perlu = max(0, int(-(-r.armada * occ0 * demand // target)) - r.armada)
    biaya_bus = D.k("ts_biaya_2023") / D.k("ts_armada_2025a")

    a, b, c, d = st.columns(4)
    with a:
        ui.kartu("Okupansi saat ini (estimasi)", ui.persen(occ0, 0), f"{int(r.armada)} bus, 2025")
    with b:
        ok = occ1 <= target
        ui.kartu(f"Okupansi setelah skenario ({2025 + tahun_ke})", ui.persen(occ1, 0), f"{int(r.armada + tambah)} bus",
                 delta=("✅ di bawah target" if ok else "⚠️ masih di atas target"), delta_baik=ok)
    with c:
        ui.kartu(f"Bus tambahan agar ≤ {target}%", f"+{perlu}", f"total {int(r.armada + perlu)} bus")
    with d:
        ui.kartu("Perkiraan biaya operasi tambahan", ui.rupiah(perlu * biaya_bus), "per tahun",
                 "S07;S01")
    xs = list(range(0, 31))
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=[r.armada + x for x in xs],
                             y=[occ0 * demand * r.armada / (r.armada + x) for x in xs], mode="lines",
                             line=dict(color=ui.BIRU, width=2), name="Okupansi",
                             hovertemplate="%{x} bus → %{y:.0f}%<extra></extra>"))
    fig.add_hline(y=target, line_dash="dot", line_color=ui.TEKS2, annotation_text=f"target {target}%")
    fig.add_trace(go.Scatter(x=[r.armada + tambah], y=[occ1], mode="markers", marker=dict(size=12, color=ui.ORANYE),
                             name="Skenario Anda", hovertemplate="%{x} bus → %{y:.0f}%<extra></extra>"))
    fig.update_layout(xaxis_title="jumlah bus di koridor", yaxis_title="okupansi (%)", legend=dict(y=1.1))
    ui.chart(fig, 330)
    st.caption(f"Asumsi: okupansi koridor = 110% (okupansi sistem 2025) × beban per bus koridor ÷ rata-rata 7 koridor "
               f"({ui.angka(beban)} vs {ui.angka(rata)} penumpang/bus/tahun). Biaya per bus ≈ {ui.rupiah(biaya_bus)}/tahun "
               f"(biaya operasional Trans Semarang 2023 ÷ 287 bus) — ganti dengan data biaya Trans Jateng bila tersedia.")
    ui.sumber_note("S04;S09;S05;S07;S01", "Data")

# ---------------------------------------------------------------- Pindah moda
with tab2:
    st.markdown("Berapa bus yang dibutuhkan dan berapa emisi yang dihemat bila sebagian perjalanan sepeda motor pindah ke bus?")
    c1, c2, c3 = st.columns(3)
    shift = c1.slider("Perjalanan motor yang pindah ke bus", 0.5, 20.0, 5.0, 0.5, format="%.1f%%")
    km = c2.slider("Jarak rata-rata per perjalanan (km)", 2.0, 20.0, 8.0, 0.5)
    pnp_bus = c3.number_input("Penumpang per bus per hari", 50, 600, 125, 5,
                              help="Default ≈ 13,1 jt penumpang 2024 ÷ 366 hari ÷ 287 bus Trans Semarang.")
    with st.expander("Asumsi faktor emisi (ubah sesuai referensi resmi)", expanded=False):
        e1, e2, e3, e4 = st.columns(4)
        ef_motor = e1.number_input("Motor (kg CO₂/km)", 0.0, 1.0, 0.07, 0.01)
        ef_bus = e2.number_input("Bus diesel (kg CO₂/km)", 0.0, 3.0, 1.0, 0.05)
        ef_ev = e3.number_input("Bus listrik (kg CO₂/km, termasuk listrik PLN)", 0.0, 3.0, 0.6, 0.05)
        km_bus = e4.number_input("Km tempuh bus per hari", 50, 400, 200, 10)
        st.caption("Nilai default adalah perkiraan umum, bukan angka resmi. Gunakan faktor emisi KLHK/IPCC dan "
                   "faktor emisi jaringan listrik Jawa-Bali untuk laporan resmi.")
    jenis_bus = st.radio("Jenis bus tambahan", ["Diesel", "Listrik"], horizontal=True)

    trips = D.k("perjalanan_harian")
    share_motor = 1553242 / 1917278
    pindah = trips * share_motor * shift / 100
    bus = pindah / pnp_bus
    hemat = pindah * km * ef_motor
    tambah_emisi = bus * km_bus * (ef_bus if jenis_bus == "Diesel" else ef_ev)
    neto = (hemat - tambah_emisi) * 365 / 1000

    a, b, c, d = st.columns(4)
    with a:
        ui.kartu("Perjalanan pindah ke bus", ui.singkat(pindah), "per hari")
    with b:
        ui.kartu("Bus tambahan dibutuhkan", ui.angka(bus), f"≈ {ui.persen(bus / D.k('ts_armada_2025a') * 100, 0)} armada Trans Semarang")
    with c:
        ui.kartu("Sepeda motor berkurang di jalan", ui.singkat(pindah / 2), "per hari (asumsi 2 perjalanan/orang)")
    with d:
        ui.kartu("Emisi CO₂ neto dihemat", f"{ui.angka(neto)} ton", "per tahun",
                 delta="✅ menghemat" if neto > 0 else "⚠️ bertambah", delta_baik=neto > 0)
    fig = go.Figure(go.Waterfall(
        x=["Emisi motor yang hilang", f"Emisi bus {jenis_bus.lower()} tambahan", "Neto"],
        y=[hemat * 365 / 1000, -tambah_emisi * 365 / 1000, 0],
        measure=["relative", "relative", "total"],
        increasing=dict(marker=dict(color=ui.AQUA)), decreasing=dict(marker=dict(color=ui.MERAH)),
        totals=dict(marker=dict(color=ui.BIRU)), connector=dict(line=dict(color=ui.GRID)),
        text=[ui.angka(hemat * 365 / 1000), ui.angka(-tambah_emisi * 365 / 1000), ui.angka(neto)],
        textposition="outside", hovertemplate="%{x}: %{y:,.0f} ton CO₂/tahun<extra></extra>"))
    fig.update_layout(yaxis_title="ton CO₂ per tahun")
    ui.chart(fig, 320)
    ef_pakai = ef_bus if jenis_bus == "Diesel" else ef_ev
    impas = km_bus * ef_pakai / (km * ef_motor) if km * ef_motor > 0 else float("inf")
    ui.insight(f"**Titik impas emisi: ±{ui.angka(impas)} penumpang per bus per hari.** Di bawah angka ini, bus "
               f"{jenis_bus.lower()} justru menghasilkan CO₂ per penumpang lebih besar daripada sepeda motor. "
               f"Pelajaran kebijakannya: manfaat iklim datang dari **bus yang terisi penuh** (jalur khusus, frekuensi, "
               f"integrasi feeder) dan **elektrifikasi**, bukan sekadar menambah armada. Manfaat lain tetap ada: "
               f"±{ui.singkat(pindah / 2)} motor berkurang di jalan setiap hari.")
    st.caption(f"Basis: {ui.angka(trips)} perjalanan bermotor/hari (2020) × porsi sepeda motor "
               f"{ui.persen(share_motor * 100)} (komposisi kendaraan 2023).")
    ui.sumber_note("S34;S12;S06;S01", "Data")

# ---------------------------------------------------------------- Tarif & subsidi
with tab3:
    st.markdown("Hitung pendapatan tiket, subsidi, dan **farebox ratio** Trans Semarang untuk berbagai kebijakan tarif.")
    c1, c2, c3 = st.columns(3)
    pnp = c1.number_input("Penumpang per tahun", 1_000_000, 40_000_000, 13_135_009, 100_000, format="%d")
    biaya = c2.number_input("Biaya operasional per tahun (Rp miliar)", 50.0, 600.0, 250.0, 5.0)
    porsi = c3.slider("Porsi penumpang tarif khusus/gratis", 0, 100, 25, format="%d%%",
                      help="Default 25% dikalibrasi agar pendapatan ≈ target Rp40 miliar (2024).")
    c4, c5, c6 = st.columns(3)
    t_umum = c4.number_input("Tarif umum rata-rata (Rp)", 0, 20000, 3750, 250,
                             help="Rata-rata tunai Rp4.000 dan non-tunai Rp3.500.")
    t_khusus = c5.number_input("Tarif khusus (Rp)", 0, 10000, 1000, 500)
    elastis = c6.slider("Elastisitas permintaan terhadap tarif", -1.0, 0.0, -0.3, 0.05,
                        help="−0,3 artinya kenaikan tarif 10% menurunkan penumpang 3%. Kisaran umum angkutan kota: −0,2 s.d. −0,5.")
    perubahan = (t_umum / 3750 - 1)
    pnp_adj = pnp * (1 + elastis * perubahan)
    pend = pnp_adj * ((1 - porsi / 100) * t_umum + porsi / 100 * t_khusus)
    subsidi = biaya * 1e9 - pend
    a, b, c, d = st.columns(4)
    with a:
        ui.kartu("Penumpang (setelah efek tarif)", ui.singkat(pnp_adj), "per tahun")
    with b:
        ui.kartu("Pendapatan tiket", ui.rupiah(pend), "per tahun")
    with c:
        ui.kartu("Subsidi per penumpang", ui.rupiah(subsidi / pnp_adj), "biaya − pendapatan, dibagi penumpang")
    with d:
        ui.kartu("Farebox ratio", ui.persen(pend / (biaya * 1e9) * 100), "porsi biaya ditutup tiket")
    fig = go.Figure(go.Bar(x=["Pendapatan tiket", "Subsidi pemerintah"], y=[pend / 1e9, max(subsidi, 0) / 1e9],
                           marker_color=[ui.BIRU, ui.ORANYE], marker_cornerradius=4,
                           text=[ui.rupiah(pend), ui.rupiah(max(subsidi, 0))], textposition="outside",
                           hovertemplate="%{x}: Rp%{y:,.1f} miliar<extra></extra>"))
    fig.update_layout(yaxis=dict(title="Rp miliar per tahun", range=[0, biaya * 1.15]))
    ui.chart(fig, 300)
    ui.sumber_note("S06;S07;S33", "Default dari")
