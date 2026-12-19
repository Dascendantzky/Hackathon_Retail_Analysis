"""
=============================================================
HACKATHON: Python Retail Crisis & Recovery
SCRIPT 01: Eksplorasi & Pemahaman Data
=============================================================
"""

import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

# ──────────────────────────────────────────────────────────
# KONFIGURASI – sesuaikan path file di sini
# ──────────────────────────────────────────────────────────
FILE_PATH = "data_penjualan.xlsx"   # ganti kalau nama file berbeda

# ──────────────────────────────────────────────────────────
# 1. LOAD DATA
# ──────────────────────────────────────────────────────────
print("=" * 60)
print("1. LOAD DATA")
print("=" * 60)

# Coba baca semua sheet
all_sheets = pd.read_excel(FILE_PATH, sheet_name=None)
print(f"Jumlah sheet  : {len(all_sheets)}")
print(f"Nama sheet    : {list(all_sheets.keys())}\n")

# Gabungkan semua sheet atau pilih sheet utama
if len(all_sheets) == 1:
    df = list(all_sheets.values())[0]
else:
    # Tampilkan info per sheet
    for name, sheet_df in all_sheets.items():
        print(f"Sheet '{name}': {sheet_df.shape[0]} baris x {sheet_df.shape[1]} kolom")
    # Pilih sheet pertama sebagai utama (ubah jika perlu)
    df = list(all_sheets.values())[0]
    print(f"\n>>> Menggunakan sheet: '{list(all_sheets.keys())[0]}'")

print(f"\nShape dataset : {df.shape[0]:,} baris x {df.shape[1]} kolom")

# ──────────────────────────────────────────────────────────
# 2. PREVIEW DATA
# ──────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("2. PREVIEW DATA")
print("=" * 60)

print("\n--- 5 Baris Pertama ---")
print(df.head())

print("\n--- 5 Baris Terakhir ---")
print(df.tail())

print("\n--- Nama Kolom ---")
for i, col in enumerate(df.columns):
    print(f"  [{i}] {col}")

# ──────────────────────────────────────────────────────────
# 3. TIPE DATA & MISSING VALUES
# ──────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("3. TIPE DATA & MISSING VALUES")
print("=" * 60)

info_df = pd.DataFrame({
    'Tipe Data'    : df.dtypes,
    'Non-Null'     : df.notnull().sum(),
    'Null'         : df.isnull().sum(),
    '% Null'       : (df.isnull().sum() / len(df) * 100).round(2),
    'Unique'       : df.nunique(),
    'Contoh Nilai' : [str(df[c].dropna().iloc[0]) if df[c].notna().any() else 'NaN' for c in df.columns]
})
print(info_df.to_string())

# ──────────────────────────────────────────────────────────
# 4. STATISTIK DESKRIPTIF
# ──────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("4. STATISTIK DESKRIPTIF (Kolom Numerik)")
print("=" * 60)
print(df.describe().round(2).to_string())

# ──────────────────────────────────────────────────────────
# 5. DETEKSI KOLOM PENTING
# ──────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("5. DETEKSI KOLOM PENTING (Otomatis)")
print("=" * 60)

# Deteksi kolom tanggal
date_cols = df.select_dtypes(include=['datetime64', 'datetime']).columns.tolist()
# Coba deteksi kolom tanggal dari nama
for col in df.columns:
    if any(kw in col.lower() for kw in ['tanggal', 'date', 'tgl', 'waktu', 'time', 'bulan', 'tahun']):
        if col not in date_cols:
            date_cols.append(col)
print(f"Kolom Tanggal : {date_cols}")

# Deteksi kolom numerik
num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
print(f"Kolom Numerik : {num_cols}")

# Deteksi kolom kategori penting
cat_cols = df.select_dtypes(include=['object']).columns.tolist()
print(f"Kolom Kategori: {cat_cols}")

# Deteksi kolom revenue/penjualan
revenue_cols = [c for c in num_cols if any(kw in c.lower() for kw in
    ['penjualan', 'revenue', 'total', 'harga', 'omzet', 'pendapatan', 'sales', 'amount'])]
print(f"Kolom Revenue : {revenue_cols}")

# Deteksi kolom produk/kategori
product_cols = [c for c in cat_cols if any(kw in c.lower() for kw in
    ['produk', 'product', 'kategori', 'category', 'item', 'barang', 'nama'])]
print(f"Kolom Produk  : {product_cols}")

# Deteksi kolom wilayah/toko
region_cols = [c for c in cat_cols if any(kw in c.lower() for kw in
    ['wilayah', 'region', 'kota', 'toko', 'store', 'cabang', 'area', 'provinsi'])]
print(f"Kolom Wilayah : {region_cols}")

# ──────────────────────────────────────────────────────────
# 6. PARSE TANGGAL & BUAT FITUR WAKTU
# ──────────────────────────────────────────────────────────
if date_cols:
    print("\n" + "=" * 60)
    print("6. PARSE TANGGAL & FITUR WAKTU")
    print("=" * 60)

    primary_date = date_cols[0]
    df[primary_date] = pd.to_datetime(df[primary_date], errors='coerce')

    df['tahun']        = df[primary_date].dt.year
    df['bulan']        = df[primary_date].dt.month
    df['nama_bulan']   = df[primary_date].dt.month_name()
    df['kuartal']      = df[primary_date].dt.quarter
    df['hari_minggu']  = df[primary_date].dt.day_name()
    df['minggu_ke']    = df[primary_date].dt.isocalendar().week.astype(int)

    print(f"Rentang tanggal : {df[primary_date].min()} s/d {df[primary_date].max()}")
    print(f"Total hari      : {(df[primary_date].max() - df[primary_date].min()).days}")
    print(f"\nDistribusi per Tahun:")
    print(df['tahun'].value_counts().sort_index())
    print(f"\nDistribusi per Bulan:")
    print(df['bulan'].value_counts().sort_index())

# ──────────────────────────────────────────────────────────
# 7. EKSPLORASI KOLOM KATEGORI
# ──────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("7. EKSPLORASI NILAI UNIK KATEGORI")
print("=" * 60)

for col in cat_cols[:8]:   # batasi 8 kolom pertama
    n_unique = df[col].nunique()
    top5 = df[col].value_counts().head(5)
    print(f"\n[{col}] — {n_unique} nilai unik")
    print(top5.to_string())

# ──────────────────────────────────────────────────────────
# 8. RINGKASAN UNTUK PERSIAPAN SOAL
# ──────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print("8. RINGKASAN DATASET")
print("=" * 60)
print(f"""
  Total Transaksi  : {len(df):,}
  Periode Data     : {df[date_cols[0]].min() if date_cols else 'N/A'} — {df[date_cols[0]].max() if date_cols else 'N/A'}
  Total Kolom      : {len(df.columns)}
  Missing Values   : {df.isnull().sum().sum():,} sel
""")

print("Script eksplorasi selesai. Lanjut ke script 02_analisis_krisis.py")
