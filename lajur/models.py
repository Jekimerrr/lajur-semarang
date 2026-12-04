"""Model sains data LAJUR.

1. Peramalan deret tahunan (Linear, Eksponensial, Kuadratik) + pemilihan model
   dengan Leave-One-Out Cross Validation (LOOCV) dan interval prediksi 80%.
2. Segmentasi kecamatan dengan K-Means (+ skor silhouette & PCA 2D).
3. Analisis spasial: jarak titik (macet/banjir) ke jalur bus terdekat.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
import pandas as pd
import statsmodels.api as sm
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

# --------------------------------------------------------------------------
# 1. PERAMALAN
# --------------------------------------------------------------------------
MODEL_INFO = {
    "Linear": "y = a + b·t — pertumbuhan bertambah dengan jumlah tetap per tahun.",
    "Eksponensial": "ln(y) = a + b·t — pertumbuhan dengan persentase tetap per tahun.",
    "Kuadratik": "y = a + b·t + c·t² — pertumbuhan bisa makin cepat atau melambat (rawan overfit bila data sedikit).",
}


def _design(t: np.ndarray, model: str) -> np.ndarray:
    if model == "Kuadratik":
        return sm.add_constant(np.column_stack([t, t ** 2]), has_constant="add")
    return sm.add_constant(t, has_constant="add")


def _fit(t: np.ndarray, y: np.ndarray, model: str):
    yy = np.log(y) if model == "Eksponensial" else y
    return sm.OLS(yy, _design(t, model)).fit()


def _predict(res, t_new: np.ndarray, model: str, alpha: float = 0.2) -> pd.DataFrame:
    pr = res.get_prediction(_design(t_new, model)).summary_frame(alpha=alpha)
    out = pd.DataFrame({"pred": pr["mean"], "lo": pr["obs_ci_lower"], "hi": pr["obs_ci_upper"]})
    if model == "Eksponensial":
        out = np.exp(out)
    return out.reset_index(drop=True)


@dataclass
class HasilRamalan:
    model: str
    tabel: pd.DataFrame          # tahun, pred, lo, hi
    loocv_mape: float
    r2: float
    pertumbuhan_tahunan: float   # persen / tahun (rata-rata periode ramalan)
    banding: pd.DataFrame        # perbandingan semua model


def loocv_mape(t: np.ndarray, y: np.ndarray, model: str) -> float:
    min_n = 4 if model == "Kuadratik" else 3
    if len(t) < min_n + 1:
        return float("nan")
    errs = []
    for i in range(len(t)):
        m = np.ones(len(t), bool)
        m[i] = False
        res = _fit(t[m], y[m], model)
        p = _predict(res, t[[i]], model)["pred"].iloc[0]
        errs.append(abs(p - y[i]) / y[i])
    return float(np.mean(errs) * 100)


def ramal(tahun, nilai, sampai: int, model: str | None = None) -> HasilRamalan:
    """Ramal deret tahunan hingga tahun `sampai`. Jika model=None, pilih MAPE LOOCV terkecil."""
    tahun = np.asarray(tahun, float)
    nilai = np.asarray(nilai, float)
    t0 = tahun.min()
    t = tahun - t0
    rows = []
    for m in MODEL_INFO:
        if m == "Kuadratik" and len(t) < 4:
            continue
        res = _fit(t, nilai, m)
        rows.append({"Model": m, "MAPE LOOCV (%)": loocv_mape(t, nilai, m), "R²": res.rsquared})
    banding = pd.DataFrame(rows)
    if model is None:
        valid = banding.dropna(subset=["MAPE LOOCV (%)"])
        model = valid.sort_values("MAPE LOOCV (%)").iloc[0]["Model"] if len(valid) else "Linear"
    res = _fit(t, nilai, model)
    th = np.arange(tahun.min(), sampai + 1)
    tab = _predict(res, th - t0, model)
    tab.insert(0, "tahun", th.astype(int))
    tab["lo"] = tab["lo"].clip(lower=0)
    last_obs = nilai[np.argmax(tahun)]
    end = tab["pred"].iloc[-1]
    n_years = sampai - tahun.max()
    growth = ((end / last_obs) ** (1 / n_years) - 1) * 100 if n_years > 0 and last_obs > 0 else float("nan")
    row = banding.set_index("Model").loc[model]
    return HasilRamalan(model, tab, float(row["MAPE LOOCV (%)"]), float(row["R²"]), growth, banding)


# --------------------------------------------------------------------------
# 2. SEGMENTASI KECAMATAN (K-MEANS)
# --------------------------------------------------------------------------
FITUR_SEGMEN = {
    "kepadatan_per_km2": "Kepadatan penduduk (jiwa/km²)",
    "penduduk_per_rute": "Penduduk per rute bus yang melintas",
    "koridor_utama": "Jumlah koridor utama yang melintas",
    "titik_macet_2km": "Titik rawan macet dalam radius 2 km",
    "rawan_banjir": "Rawan banjir/rob (1 = ya)",
}


def segmentasi(df: pd.DataFrame, k: int = 3, fitur: list[str] | None = None, seed: int = 42):
    fitur = fitur or list(FITUR_SEGMEN)
    X = df[fitur].astype(float).values
    Xs = StandardScaler().fit_transform(X)
    km = KMeans(n_clusters=k, n_init=20, random_state=seed).fit(Xs)
    lab = km.labels_
    sil = silhouette_score(Xs, lab) if 1 < k < len(df) else float("nan")
    pcs = PCA(n_components=2, random_state=seed).fit(Xs)
    xy = pcs.transform(Xs)
    out = df.copy()
    out["cluster"] = lab
    out["pc1"], out["pc2"] = xy[:, 0], xy[:, 1]
    # Urutkan klaster berdasarkan "kebutuhan layanan": tinggi penduduk/rute & macet, rendah koridor
    z = pd.DataFrame(Xs, columns=fitur)
    need = z.get("penduduk_per_rute", 0) + z.get("titik_macet_2km", 0) + z.get("kepadatan_per_km2", 0) \
        - z.get("koridor_utama", 0) + z.get("rawan_banjir", 0) * 0.5
    order = need.groupby(lab).mean().sort_values(ascending=False).index.tolist()
    nama = ["Prioritas tinggi", "Prioritas sedang", "Terlayani baik", "Segmen 4", "Segmen 5"]
    mapping = {c: nama[i] for i, c in enumerate(order)}
    out["segmen"] = out["cluster"].map(mapping)
    elbow = []
    for kk in range(2, min(7, len(df))):
        m = KMeans(n_clusters=kk, n_init=20, random_state=seed).fit(Xs)
        elbow.append({"k": kk, "inersia": m.inertia_, "silhouette": silhouette_score(Xs, m.labels_)})
    return out, sil, pd.DataFrame(elbow), pcs.explained_variance_ratio_


def indeks_prioritas(df: pd.DataFrame, bobot: dict[str, float]) -> pd.Series:
    """Skor 0-100: jumlah tertimbang z-score (min-max) tiap fitur. Fitur koridor dibalik (lebih banyak = lebih rendah)."""
    s = pd.Series(0.0, index=df.index)
    total = sum(abs(w) for w in bobot.values()) or 1
    for f, w in bobot.items():
        x = df[f].astype(float)
        rng = x.max() - x.min()
        norm = (x - x.min()) / rng if rng else x * 0
        if f == "koridor_utama":
            norm = 1 - norm
        s += w * norm
    return (s / total * 100).round(1)


# --------------------------------------------------------------------------
# 3. ANALISIS SPASIAL
# --------------------------------------------------------------------------
R_BUMI = 6_371_000.0


def haversine(lat1, lon1, lat2, lon2) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * R_BUMI * math.asin(math.sqrt(a))


def _jarak_ke_segmen(p, a, b) -> float:
    """Jarak (m) titik p ke segmen a-b, proyeksi equirectangular (akurat untuk skala kota)."""
    lat0 = math.radians(p[0])

    def xy(q):
        return (math.radians(q[1]) * math.cos(lat0) * R_BUMI, math.radians(q[0]) * R_BUMI)

    px, py = xy(p)
    ax, ay = xy(a)
    bx, by = xy(b)
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy
    t = 0 if L2 == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L2))
    cx, cy = ax + t * dx, ay + t * dy
    return math.hypot(px - cx, py - cy)


def jarak_ke_rute(lat: float, lon: float, rute: dict[str, list]) -> tuple[str, float]:
    best, dmin = "", float("inf")
    for nama, pts in rute.items():
        for a, b in zip(pts[:-1], pts[1:]):
            d = _jarak_ke_segmen((lat, lon), a, b)
            if d < dmin:
                best, dmin = nama, d
    return best, dmin


def hitung_titik_sekitar(df_kec: pd.DataFrame, titik: pd.DataFrame, radius_m: float = 2000) -> pd.Series:
    return df_kec.apply(
        lambda r: int(sum(haversine(r["lat"], r["lon"], t.lat, t.lon) <= radius_m for t in titik.itertuples())), axis=1
    )


# --------------------------------------------------------------------------
# 4. PRESKRIPTIF: OPTIMASI ALOKASI ARMADA
# --------------------------------------------------------------------------
OKUPANSI_SISTEM_2025 = 110.0  # % (Pemprov Jateng via detik.com, Feb 2026)


def okupansi_awal(kor: pd.DataFrame, okupansi_sistem: float = OKUPANSI_SISTEM_2025) -> pd.Series:
    """Estimasi okupansi tiap koridor = okupansi sistem × beban per bus koridor ÷ beban rata-rata sistem."""
    rata = kor["penumpang_2025"].sum() / kor["armada"].sum()
    beban = kor["penumpang_2025"] / kor["armada"]
    return okupansi_sistem * beban / rata


def alokasi_minimax(armada: np.ndarray, okupansi: np.ndarray, n_bus: int, maks_per_koridor: int | None = None):
    """Bagi n_bus ke koridor agar okupansi TERTINGGI sekecil mungkin.

    Okupansi koridor i setelah menerima x bus = okupansi_i × armada_i / (armada_i + x) (permintaan tetap).
    Karena fungsi ini turun monoton, algoritma greedy (selalu beri 1 bus ke koridor terpadat saat itu)
    menghasilkan solusi optimal untuk tujuan minimax.
    Mengembalikan (tambahan per koridor, riwayat okupansi maksimum per langkah).
    """
    armada = np.asarray(armada, float)
    beban = np.asarray(okupansi, float) * armada  # 'kursi-penuh' setara, konstan
    x = np.zeros(len(armada), int)
    riwayat = [float((beban / armada).max())]
    for _ in range(int(n_bus)):
        occ = beban / (armada + x)
        if maks_per_koridor is not None:
            occ = np.where(x >= maks_per_koridor, -np.inf, occ)
        i = int(np.argmax(occ))
        if not np.isfinite(occ[i]):
            break
        x[i] += 1
        riwayat.append(float((beban / (armada + x)).max()))
    return x, riwayat


def bus_minimum_untuk_target(armada: np.ndarray, okupansi: np.ndarray, target: float) -> np.ndarray:
    armada = np.asarray(armada, float)
    perlu = np.ceil(armada * np.asarray(okupansi, float) / target) - armada
    return np.clip(perlu, 0, None).astype(int)
