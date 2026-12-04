# LAJUR Semarang
**Layanan Analitik Jalur & Urban Rute**: dashboard web transportasi Kota Semarang berbasis data publik, dilengkapi machine learning dan simulator kebijakan.

Dibangun dengan Python dan Streamlit. Grafik memakai Plotly, peta memakai Folium (Leaflet + OpenStreetMap), dan model memakai scikit-learn serta statsmodels.

---

## Fitur

| Halaman | Isi |
|---|---|
| **Beranda** | Kartu KPI dengan filter tahun, progres peremajaan armada, armada Trans Jateng, tren kendaraan, indeks pertumbuhan angkutan umum vs kendaraan pribadi, dan *temuan utama* yang dihitung otomatis |
| **Trans Semarang** | Penumpang per tahun, komposisi armada, perbandingan angka armada antar sumber, tarif, biaya dan subsidi per penumpang, farebox ratio, daftar koridor (dengan filter), serta peta jalur |
| **Trans Jateng** | Tren penumpang 2017–2025, penumpang per koridor 2024 vs 2025, dan beban per bus per hari (proksi kepadatan) |
| **Kendaraan Pribadi** | Tren (BPS / Korlantas), komposisi motor vs mobil, rasio kendaraan per 1.000 penduduk, dan perbandingan dengan kapasitas bus |
| **Kereta Api & Antarmoda** | Lonjakan Lebaran di Tawang & Poncol, Daop 4 per semester, kedatangan per stasiun, dan Bandara Ahmad Yani |
| **Peta Mobilitas** | Peta berlapis: titik macet, banjir/rob, jalur bus, terminal, stasiun. Ada analisis otomatis *titik macet mana yang sudah dilewati bus* |
| **Kerangka Analitik** | Peta 4 jenis analitik (Deskriptif → Diagnostik → Prediktif → Preskriptif): pertanyaan, metode, halaman, dan alur cerita untuk presentasi |
| **Diagnostik** | ① Kontrafaktual kebijakan tarif Rp1.000 Trans Jateng + korelasi Spearman beban vs pertumbuhan koridor; ② matriks korelasi faktor kecamatan dengan p-value; ③ dekomposisi kontribusi pertumbuhan kendaraan per jenis |
| **Optimasi Armada** | Preskriptif: optimasi minimax membagi N bus baru antar koridor Trans Jateng berdasarkan anggaran, dibandingkan dengan pembagian rata, plus kurva manfaat marjinal |
| **Prediksi (ML)** | Peramalan tren dengan 3 model (Linear, Eksponensial, Kuadratik), pemilihan model otomatis via LOOCV, dan interval prediksi 80% |
| **Prioritas Wilayah (ML)** | Indeks Prioritas Layanan per kecamatan (bobot bisa diatur) dan segmentasi K-Means (silhouette, PCA, metode siku) |
| **Simulator Kebijakan** | Tambah armada → okupansi; pindah moda → kebutuhan bus & emisi CO₂ (dengan titik impas); tarif → pendapatan, subsidi, farebox |
| **Katalog Data & Sumber** | Pratinjau dan unduh setiap CSV, unduh semua data (ZIP), daftar sumber bertautan, catatan kualitas data, dan laporan ringkas otomatis |
| **Tentang & Model Bisnis** | Masalah, pengguna, paket harga (rancangan), keunggulan, dan peta jalan |

Setiap halaman diberi **lencana jenis analitik** (Deskriptif, Diagnostik, Prediktif, Preskriptif, Eksploratif), dan Beranda ditutup dengan kartu **Kesimpulan & Rekomendasi** yang merangkum keempat jenis analitik secara otomatis.

Setiap grafik mencantumkan **sumber dan tanggal data**, ada tooltip angka detail, dan tampilan tetap rapi di HP maupun laptop.

---

## Cara menjalankan di komputer sendiri

```bash
# 1. (opsional) buat virtual environment
python -m venv .venv
# Windows: .venv\Scripts\activate    |  macOS/Linux: source .venv/bin/activate

# 2. pasang dependensi
pip install -r requirements.txt

# 3. jalankan
streamlit run app.py
```
Browser akan terbuka di `http://localhost:8501`. Peta membutuhkan koneksi internet untuk memuat ubin OpenStreetMap.

## Publikasi online gratis (Streamlit Community Cloud)
1. Unggah folder ini ke repositori GitHub.
2. Buka **share.streamlit.io**, pilih *New app*, lalu pilih repo, branch, dan file `app.py`.
3. Klik *Deploy*. Anda akan mendapat tautan publik yang bisa dibagikan ke dosen atau calon pengguna.

---

## Struktur folder
```
lajur-semarang/
├── app.py                  # navigasi & kerangka aplikasi
├── pages/                  # satu file per halaman
├── lajur/
│   ├── data.py             # pemuat CSV + data turunan kecamatan
│   ├── models.py           # peramalan, K-Means, analisis spasial
│   ├── peta.py             # pembuat peta Folium berlapis
│   └── ui.py               # gaya, kartu KPI, format angka Indonesia, tema grafik
├── data/                   # SEMUA angka dashboard ada di sini (CSV)
│   ├── sumber.csv          # daftar sumber (id S01, S02, …) + tautan
│   ├── kpi.csv             # indikator tunggal
│   └── …                   # 1 file per tabel
├── .streamlit/config.toml  # tema warna
└── requirements.txt
```

## Cara memperbarui data
Cukup **edit file CSV** di folder `data/` (bisa dibuka di Excel), lalu muat ulang aplikasi. Contoh:
- Penumpang Trans Semarang 2025 sudah keluar? Tambah baris di `trans_semarang_tahunan.csv`.
- Data kendaraan BPS 2025? Tambah baris di `kendaraan.csv` dengan `lembaga = BPS Jateng`.
- Sumber baru? Tambah ke `sumber.csv` (misalnya `S40`), lalu rujuk id-nya di kolom `sumber`.

Grafik, prediksi, dan simulator akan otomatis memakai data baru.

---

## Metodologi singkat
- **Peramalan:** OLS (statsmodels). Model eksponensial dilatih pada ln(y). Model dipilih dengan MAPE *Leave-One-Out Cross Validation*, dan interval prediksi 80% memakai distribusi t.
- **Indeks Prioritas Layanan:** normalisasi min-maks tiap fitur (kepadatan, penduduk per rute, minim koridor, titik macet ≤ 2 km, rawan banjir), lalu dijumlahkan dengan bobot yang diatur pengguna. Skornya 0–100.
- **Segmentasi:** fitur distandarkan (z-score), dikelompokkan dengan K-Means (20 inisialisasi), diukur dengan skor silhouette, dan divisualisasikan dengan PCA 2D.
- **Diagnostik:** kontrafaktual (model tren dilatih hanya dengan data sebelum kebijakan, dibandingkan dengan aktual + interval 80%), korelasi Spearman dengan p-value (scipy), dan dekomposisi kontribusi pertumbuhan.
- **Optimasi armada:** variabel keputusan berupa tambahan bus per koridor; tujuan meminimalkan okupansi tertinggi; batasan anggaran dan maksimum per koridor. Algoritma greedy optimal untuk minimax karena okupansi turun monoton.
- **Analisis spasial:** jarak titik ke segmen jalur (proyeksi equirectangular) untuk menentukan status "dilewati bus".

## Batasan (penting untuk presentasi)
- Data publik hanya berisi **3–7 titik per indikator**, jadi prediksi bersifat indikatif.
- **Jalur bus digambar skematik** (garis antar titik penting di deskripsi rute) dan **koordinat titik macet/banjir adalah perkiraan** (kode sumber `X00`). Untuk versi produksi, gunakan GTFS/OpenStreetMap dan data Dishub.
- Data BPS dan Korlantas berbeda metode, jadi grafik memisahkan keduanya dengan warna.
- Faktor emisi di simulator adalah **asumsi yang bisa diubah**, bukan angka resmi.

## Data yang masih perlu dicari
Penumpang Trans Semarang per koridor per bulan (PPID Kota Semarang), kendaraan per jenis 2019–2022 (BPS Jateng), geometri halte & jalur (GTFS/OSM), titik kemacetan resmi (Dishub/ATCS), dan peta rawan banjir (BPBD).

---
*Versi data: Desember 2026. Daftar sumber lengkap ada di `data/sumber.csv` dan di halaman Katalog Data.*..
