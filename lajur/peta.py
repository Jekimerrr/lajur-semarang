"""Pembuat peta Folium (Leaflet + OpenStreetMap) dengan lapisan yang bisa dinyalakan/dimatikan."""
from __future__ import annotations

import folium
from folium.plugins import Fullscreen, MeasureControl

from lajur import data as D
from lajur import ui

PUSAT = (-7.005, 110.41)

WARNA_RUTE = {
    "K1": "#257de0", "K2": "#f47230", "K3A": "#00b894", "K3B": "#00b894", "K4": "#f2a600",
    "K5": "#ee7fac", "K6": "#008a17", "K7": "#6a4ce2", "K8": "#ec4647",
    "TJ Semarang-Bawen": "#13294b", "TJ Semarang-Kendal": "#13294b", "TJ Semarang-Grobogan": "#13294b",
}

IKON = {
    "Rawan macet": ("red", "car", "fa"),
    "Rawan banjir/rob": ("cadetblue", "tint", "fa"),
    "Terminal": ("darkblue", "bus", "fa"),
    "Stasiun": ("purple", "train", "fa"),
    "Bandara": ("gray", "plane", "fa"),
    "Pelabuhan": ("gray", "ship", "fa"),
}


def peta_dasar(zoom: int = 12) -> folium.Map:
    m = folium.Map(location=PUSAT, zoom_start=zoom, tiles=None, control_scale=True)
    folium.TileLayer("OpenStreetMap", name="OpenStreetMap", control=True).add_to(m)
    Fullscreen(position="topleft").add_to(m)
    return m


def tambah_rute(m: folium.Map, kode: list[str] | None = None, tampil: bool = True, nama_layer: str | None = None):
    r = D.rute()
    kor = D.load("trans_semarang_koridor").set_index("kode")
    pilih = [k for k in r["rute"] if (kode is None or k in kode)]
    groups = {}
    for k in pilih:
        is_tj = k.startswith("TJ")
        layer = nama_layer or ("Jalur Trans Jateng" if is_tj else "Jalur koridor Trans Semarang")
        if layer not in groups:
            groups[layer] = folium.FeatureGroup(name=layer, show=tampil).add_to(m)
        if k in kor.index:
            row = kor.loc[k]
            tip = f"<b>{k}</b>: {row.asal} – {row.tujuan}<br>{row.lintasan_utama}<br>Jam: {row.jam_operasi}"
        else:
            tip = f"<b>{k}</b>"
        folium.PolyLine(r["rute"][k], color=WARNA_RUTE.get(k, "#555"), weight=5 if not is_tj else 4,
                        opacity=0.85, dash_array="8 6" if is_tj else None, tooltip=folium.Tooltip(tip)).add_to(groups[layer])
        # titik perhentian penting (perkiraan)
        for nama, (lat, lon) in zip(r["rute_titik"][k], r["rute"][k]):
            folium.CircleMarker((lat, lon), radius=3.5, color="white", weight=1.5, fill=True,
                                fill_color=WARNA_RUTE.get(k, "#555"), fill_opacity=1,
                                tooltip=f"{nama} ({k})").add_to(groups[layer])
    return m


def tambah_titik(m: folium.Map, kategori: list[str], show: dict[str, bool] | None = None):
    df = D.load("titik_peta")
    for kat in kategori:
        sub = df[df.kategori == kat]
        if sub.empty:
            continue
        fg = folium.FeatureGroup(name=kat, show=(show or {}).get(kat, True)).add_to(m)
        warna, ikon, prefix = IKON.get(kat, ("blue", "info-sign", "glyphicon"))
        for r in sub.itertuples():
            src = D.sumber_label(r.sumber) if r.sumber != "X00" else "Ditandai manual (perkiraan) — perlu verifikasi"
            waktu = f"<br><i>Waktu:</i> {r.waktu}" if isinstance(r.waktu, str) and r.waktu else ""
            popup = f"<b>{r.nama}</b><br>{r.keterangan}{waktu}<br><small>Sumber: {src}</small>"
            folium.Marker((r.lat, r.lon), tooltip=r.nama, popup=folium.Popup(popup, max_width=280),
                          icon=folium.Icon(color=warna, icon=ikon, prefix=prefix)).add_to(fg)
            if kat == "Rawan banjir/rob":
                folium.Circle((r.lat, r.lon), radius=450, color="#2b7bb9", weight=1, fill=True,
                              fill_opacity=0.15).add_to(fg)
    return m


def tambah_kecamatan(m: folium.Map, df, kolom: str, label: str, show: bool = False):
    fg = folium.FeatureGroup(name=label, show=show).add_to(m)
    vmax = df[kolom].max() or 1
    for r in df.itertuples():
        v = getattr(r, kolom)
        folium.CircleMarker((r.lat, r.lon), radius=8 + 22 * (v / vmax), color=ui.NAVY, weight=1,
                            fill=True, fill_color=ui.KUNING, fill_opacity=0.45,
                            tooltip=f"<b>{r.kecamatan}</b><br>{label}: {ui.angka(v)}").add_to(fg)
    return m


def selesai(m: folium.Map, measure: bool = True):
    if measure:
        MeasureControl(position="bottomleft", primary_length_unit="meters", secondary_length_unit="kilometers").add_to(m)
    folium.LayerControl(collapsed=False).add_to(m)
    return m
