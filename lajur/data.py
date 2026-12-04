"""Pemuat data. Semua angka berasal dari file CSV di folder data/.

Untuk memperbarui dashboard cukup edit CSV-nya; aplikasi akan membaca ulang.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import streamlit as st

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


@st.cache_data
def load(name: str) -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / f"{name}.csv")


@st.cache_data
def rute() -> dict:
    return json.loads((DATA_DIR / "rute_perkiraan.json").read_text())


@st.cache_data
def sumber() -> pd.DataFrame:
    return load("sumber").set_index("id")


@st.cache_data
def kpi() -> pd.DataFrame:
    return load("kpi").set_index("kunci")


def k(kunci: str) -> float:
    """Ambil nilai KPI tunggal berdasarkan kunci."""
    return float(kpi().loc[kunci, "nilai"])


def k_row(kunci: str) -> pd.Series:
    return kpi().loc[kunci]


@st.cache_data
def kecamatan() -> pd.DataFrame:
    """Data kecamatan + turunan: penduduk & luas dihitung dari persentase dan kepadatan.

    Basis penduduk 1.694.743 jiwa (BPS, Semarang Dalam Angka 2024 = data 2023).
    """
    df = load("kecamatan").copy()
    basis = 1_694_743
    df["penduduk"] = (df["persen_penduduk"] / 100 * basis).round().astype(int)
    df["luas_km2"] = (df["penduduk"] / df["kepadatan_per_km2"]).round(2)

    kor = load("trans_semarang_koridor")
    utama = kor[kor["jenis"] == "Koridor utama"]
    feeder = kor[kor["jenis"] != "Koridor utama"]

    def hitung(subset: pd.DataFrame, kec: str) -> int:
        return int(subset["kecamatan_dilalui"].fillna("").str.split(";").apply(lambda xs: kec in xs).sum())

    def daftar(kec: str) -> str:
        m = kor["kecamatan_dilalui"].fillna("").str.split(";").apply(lambda xs: kec in xs)
        return ", ".join(kor.loc[m, "kode"])

    df["koridor_utama"] = df["kecamatan"].apply(lambda x: hitung(utama, x))
    df["feeder_malam"] = df["kecamatan"].apply(lambda x: hitung(feeder, x))
    df["layanan"] = df["kecamatan"].apply(daftar)
    df["penduduk_per_rute"] = (df["penduduk"] / (df["koridor_utama"] + 0.5 * df["feeder_malam"]).clip(lower=0.5)).round()
    return df


def sumber_label(ids: str) -> str:
    """Ubah 'S01;S02' menjadi teks 'Mojok.co (2025-01-07); RRI ...'."""
    src = sumber()
    parts = []
    for sid in str(ids).replace(",", ";").split(";"):
        sid = sid.strip()
        if sid in src.index:
            r = src.loc[sid]
            parts.append(f"{r['penerbit']} ({r['tanggal']})")
    return "; ".join(parts)
