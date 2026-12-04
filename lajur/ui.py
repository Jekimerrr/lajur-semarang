"""Komponen tampilan: gaya, kartu KPI, label sumber, format angka, tema grafik."""
from __future__ import annotations

import html

import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

from lajur.data import sumber, sumber_label

# Palet kategorikal (urutan tetap, sudah tervalidasi untuk buta warna)
BIRU = "#257de0"
ORANYE = "#f47230"
AQUA = "#00b894"
KUNING = "#f2a600"
MAGENTA = "#ee7fac"
HIJAU = "#008a17"
UNGU = "#6a4ce2"
MERAH = "#ec4647"
SERIES = [BIRU, ORANYE, AQUA, KUNING, MAGENTA, HIJAU, UNGU, MERAH]
ABU = "#9aa3ad"
NAVY = "#13294b"
AMBER = "#f2b134"
TEKS = "#191919"
TEKS2 = "#5b6573"
GRID = "#e8ecf1"

# Status (hanya untuk keadaan, selalu disertai ikon + label)
STATUS = {"baik": "#0aac23", "waspada": "#fbb315", "serius": "#f18a59", "kritis": "#dc3c3d"}


def _template() -> go.layout.Template:
    t = go.layout.Template()
    t.layout = go.Layout(
        font=dict(family="Inter, Segoe UI, Roboto, sans-serif", size=13, color=TEKS),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        colorway=SERIES,
        separators=",.",
        hovermode="closest",
        hoverlabel=dict(bgcolor="white", bordercolor=GRID, font=dict(color=TEKS, size=13)),
        margin=dict(l=8, r=8, t=36, b=8),
        xaxis=dict(showgrid=False, tickformat=",~f", linecolor="#c9d1da", ticks="outside", tickcolor="#c9d1da",
                   tickfont=dict(color=TEKS2), title=dict(font=dict(color=TEKS2))),
        yaxis=dict(gridcolor=GRID, tickformat=",~f", zeroline=False, linecolor="rgba(0,0,0,0)",
                   tickfont=dict(color=TEKS2), title=dict(font=dict(color=TEKS2))),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0,
                    font=dict(color=TEKS2), title=dict(text="")),
        bargap=0.35,
        title=dict(font=dict(size=15, color=TEKS), x=0, xanchor="left"),
    )
    return t


pio.templates["lajur"] = _template()
pio.templates.default = "plotly_white+lajur"

PLOTLY_CONFIG = {"displaylogo": False, "modeBarButtonsToRemove": ["lasso2d", "select2d"], "locale": "id"}


def chart(fig: go.Figure, height: int = 360):
    fig.update_layout(height=height)
    st.plotly_chart(fig, width="stretch", config=PLOTLY_CONFIG)


# ---------- Format angka (gaya Indonesia) ----------
def angka(n: float, des: int = 0) -> str:
    if n is None:
        return "-"
    s = f"{n:,.{des}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def singkat(n: float) -> str:
    """1.875.781 -> '1,88 jt'; 497.297 -> '497 rb'; 250e9 -> 'Rp?' (pakai rupiah())."""
    a = abs(n)
    if a >= 1e9:
        return f"{angka(n / 1e9, 2)} M"
    if a >= 1e6:
        return f"{angka(n / 1e6, 2)} jt"
    if a >= 1e4:
        return f"{angka(n / 1e3, 0)} rb"
    return angka(n, 0)


def rupiah(n: float) -> str:
    a = abs(n)
    if a >= 1e12:
        return f"Rp{angka(n / 1e12, 2)} triliun"
    if a >= 1e9:
        return f"Rp{angka(n / 1e9, 1)} miliar"
    if a >= 1e6:
        return f"Rp{angka(n / 1e6, 1)} juta"
    return f"Rp{angka(n, 0)}"


def persen(x: float, des: int = 1) -> str:
    return f"{angka(x, des)}%"


# ---------- Gaya halaman ----------
CSS = f"""
<style>
:root {{ --navy:{NAVY}; --amber:{AMBER}; }}
[data-testid="stSidebar"] {{ background: var(--navy); }}
[data-testid="stSidebar"] * {{ color: #e8eef7; }}
[data-testid="stSidebar"] [data-testid="stSidebarNavLink"] {{ border-radius: 8px; padding: 6px 10px; }}
[data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"] {{ background: #24487a; }}
[data-testid="stSidebar"] [data-testid="stSidebarNavLink"]:hover {{ background: #1d3a64; }}
[data-testid="stSidebar"] [data-testid="stSidebarNavSeparator"] {{ border-color:#2b4a75; }}
[data-testid="stSidebar"] [data-baseweb="select"] * {{ color: {TEKS} !important; }}
[data-testid="stSidebar"] .stCaption, [data-testid="stSidebar"] small {{ color:#a9b8cc !important; }}
.block-container {{ padding-top: 1.6rem; max-width: 1280px; }}
h1, h2, h3 {{ letter-spacing: -0.01em; }}
[data-testid="stMainBlockContainer"] h3 {{ font-size: 1.15rem; padding-top:.2rem; }}
[data-testid="stLogo"] {{ height: 2.4rem; }}
.lj-brand {{ font-weight: 800; font-size: 1.9rem; letter-spacing: .04em; color:#fff; line-height:1; }}
.lj-brand span {{ color: var(--amber); }}
.lj-sub {{ color:#a9b8cc; font-size:.85rem; margin-top:.25rem; }}
.lj-header h1 {{ margin-bottom: 0; font-size: 1.75rem; }}
.lj-header p {{ color: {TEKS2}; margin-top: .2rem; }}
.lj-card {{ background:#fff; border:1px solid #e3e8ee; border-radius:14px; padding:16px 18px; height:100%;
            box-shadow: 0 1px 2px rgba(16,24,40,.04); }}
.lj-card .lbl {{ color:{TEKS2}; font-size:.88rem; }}
.lj-card .val {{ font-size:2rem; font-weight:750; color:{NAVY}; line-height:1.15; margin:.2rem 0; }}
.lj-card .val small {{ font-size:1rem; font-weight:600; color:{TEKS2}; }}
.lj-card .note {{ color:{TEKS2}; font-size:.78rem; }}
.lj-card .delta {{ font-size:.82rem; font-weight:600; }}
.lj-src {{ color:#7a8492; font-size:.76rem; margin-top:-.3rem; margin-bottom:.6rem; }}
.lj-src a {{ color:#7a8492; }}
.lj-pill {{ display:inline-block; padding:2px 10px; border-radius:999px; font-size:.75rem; font-weight:600;
           background:#fff4da; color:#7a5200; border:1px solid #f6dc9c; }}
.lj-insight {{ background:#fff; border-left:4px solid var(--amber); border-radius:10px; padding:12px 16px;
              margin-bottom:10px; border-top:1px solid #eef1f5; border-right:1px solid #eef1f5; border-bottom:1px solid #eef1f5; }}
.lj-bar {{ background:#edf1f5; border-radius:6px; height:14px; overflow:hidden; }}
.lj-bar > div {{ height:100%; border-radius:6px; background:{BIRU}; }}
@media (max-width: 640px) {{ .lj-card .val {{ font-size:1.6rem; }} .lj-header h1 {{ font-size:1.4rem; }} }}
</style>
"""


def setup_css():
    st.markdown(CSS, unsafe_allow_html=True)


def header(judul: str, sub: str):
    st.markdown(f'<div class="lj-header"><h1>{html.escape(judul)}</h1><p>{html.escape(sub)}</p></div>',
                unsafe_allow_html=True)


def kartu(label: str, nilai: str, catatan: str = "", sumber_ids: str = "", satuan: str = "", delta: str = "",
          delta_baik: bool | None = None):
    src = sumber_label(sumber_ids) if sumber_ids else ""
    note = " · ".join(x for x in [catatan, src] if x)
    dcol = TEKS2 if delta_baik is None else ("#0a7d1f" if delta_baik else "#b42318")
    dhtml = f'<div class="delta" style="color:{dcol}">{html.escape(delta)}</div>' if delta else ""
    sat = f" <small>{html.escape(satuan)}</small>" if satuan else ""
    st.markdown(
        f'<div class="lj-card"><div class="lbl">{html.escape(label)}</div>'
        f'<div class="val">{html.escape(nilai)}{sat}</div>{dhtml}'
        f'<div class="note">{html.escape(note)}</div></div>',
        unsafe_allow_html=True,
    )


def sumber_note(ids: str, prefix: str = "Sumber"):
    """Tulis label sumber + tautan di bawah grafik."""
    src = sumber()
    links = []
    for sid in str(ids).replace(",", ";").split(";"):
        sid = sid.strip()
        if sid not in src.index:
            continue
        r = src.loc[sid]
        name = html.escape(f"{r['penerbit']} ({r['tanggal']})")
        url = r.get("url")
        links.append(f'<a href="{html.escape(str(url))}" target="_blank">{name}</a>' if isinstance(url, str) and url else name)
    if links:
        st.markdown(f'<div class="lj-src">{prefix}: {"; ".join(links)}</div>', unsafe_allow_html=True)


def progress(label_kiri: str, label_kanan: str, frac: float, warna: str = BIRU, bawah_kiri: str = "", bawah_kanan: str = ""):
    frac = max(0.0, min(1.0, frac))
    st.markdown(
        f'<div style="display:flex;justify-content:space-between;margin:.4rem 0 .3rem"><span>{html.escape(label_kiri)}</span>'
        f'<b>{html.escape(label_kanan)}</b></div>'
        f'<div class="lj-bar"><div style="width:{frac*100:.1f}%;background:{warna}"></div></div>'
        f'<div style="display:flex;justify-content:space-between;color:{TEKS2};font-size:.82rem;margin-top:.3rem">'
        f'<span>{html.escape(bawah_kiri)}</span><span>{html.escape(bawah_kanan)}</span></div>',
        unsafe_allow_html=True,
    )


def _md_inline(t: str) -> str:
    import re
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    return re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<i>\1</i>", t)


def insight(teks_md: str):
    st.markdown(f'<div class="lj-insight">{_md_inline(teks_md)}</div>', unsafe_allow_html=True)


def pill(teks: str):
    st.markdown(f'<span class="lj-pill">{html.escape(teks)}</span>', unsafe_allow_html=True)


def sidebar_brand():
    from pathlib import Path
    here = Path(__file__).parent
    st.logo(str(here / "logo.svg"), size="large", icon_image=str(here / "logo_dark.svg"))


# ---------- Label jenis analitik ----------
JENIS_ANALITIK = {
    "Deskriptif": ("#e8f1fc", "#1757ac", "📊", "Apa yang terjadi?"),
    "Diagnostik": ("#e3f7f2", "#00664f", "🔍", "Mengapa terjadi?"),
    "Prediktif": ("#fdeee6", "#a3410f", "📈", "Apa yang akan terjadi?"),
    "Preskriptif": ("#efebfc", "#4a2fb5", "🎯", "Apa yang sebaiknya dilakukan?"),
    "Eksploratif": ("#fdf3d9", "#7a5200", "🧭", "Pola apa yang tersembunyi?"),
}


def jenis(*daftar: str):
    """Tampilkan lencana jenis analitik di bawah judul halaman."""
    chips = []
    for j in daftar:
        bg, fg, ikon, tanya = JENIS_ANALITIK[j]
        chips.append(f'<span title="{tanya}" style="display:inline-block;margin:0 6px 6px 0;padding:3px 11px;'
                     f'border-radius:999px;background:{bg};color:{fg};font-size:.78rem;font-weight:650;'
                     f'border:1px solid {fg}33">{ikon} Analitik {j}</span>')
    st.markdown('<div style="margin:-.4rem 0 .6rem">' + "".join(chips) + "</div>", unsafe_allow_html=True)
