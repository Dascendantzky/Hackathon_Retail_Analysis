"""
=============================================================
HACKATHON: Python Retail Crisis & Recovery
SCRIPT 00: MASTER RUNNER — Semua Analisis dalam 1 File
=============================================================
Dataset: data_penjualan.xlsx
Kolom  :
  - nomor_struk   : ID transaksi (misal INV-00000001)
  - tgl_transaksi : Tanggal transaksi (format DD-MM-YYYY)
  - kode_produk   : Kode produk
  - nama_produk   : Nama produk
  - jumlah_terjual: Qty / unit terjual
  - harga         : Harga satuan (Rp)
  - total_nilai   : Total nilai transaksi (Rp)
=============================================================
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import matplotlib.gridspec as gridspec
import seaborn as sns
from scipy import stats
import os
import warnings
warnings.filterwarnings('ignore')

# ── Setup Output Folder ───────────────────────────────────
os.makedirs('output', exist_ok=True)
plt.rcParams.update({'figure.dpi': 130, 'font.size': 10})
RUPIAH = lambda x, _: f'Rp {x/1e6:.1f}M'

# ╔══════════════════════════════════════════════════════════╗
# ║                  LOAD & PREP DATA                       ║
# ╚══════════════════════════════════════════════════════════╝
FILE_PATH = "data_penjualan.xlsx"

print("=" * 65)
print("  HACKATHON — Python Retail Crisis & Recovery")
print("=" * 65)

df = pd.read_excel(FILE_PATH)

# Parse tanggal (format DD-MM-YYYY)
df['tgl_transaksi'] = pd.to_datetime(df['tgl_transaksi'], dayfirst=True, errors='coerce')

# Fitur waktu
df['tahun']       = df['tgl_transaksi'].dt.year
df['bulan']       = df['tgl_transaksi'].dt.month
df['nama_bulan']  = df['tgl_transaksi'].dt.month_name()
df['kuartal']     = df['tgl_transaksi'].dt.quarter
df['hari']        = df['tgl_transaksi'].dt.day_name()
df['periode']     = df['tgl_transaksi'].dt.to_period('M')
df['periode_str'] = df['periode'].astype(str)

print(f"\n📦 Shape          : {df.shape[0]:,} baris x {df.shape[1]} kolom")
print(f"📅 Rentang tanggal: {df['tgl_transaksi'].min().date()} → {df['tgl_transaksi'].max().date()}")
print(f"🧾 Total struk    : {df['nomor_struk'].nunique():,}")
print(f"🛒 Total produk   : {df['nama_produk'].nunique():,} produk ({df['kode_produk'].nunique():,} kode unik)")
print(f"💰 Total revenue  : Rp {df['total_nilai'].sum():,.0f}")
print(f"📦 Total unit     : {df['jumlah_terjual'].sum():,.0f}")


# ╔══════════════════════════════════════════════════════════╗
# ║  BAGIAN 1: EKSPLORASI DATA                              ║
# ╚══════════════════════════════════════════════════════════╝
print("\n" + "=" * 65)
print("  BAGIAN 1: EKSPLORASI DATA")
print("=" * 65)

# --- 1A. Info kolom & missing values ---
print("\n[1A] INFO KOLOM & MISSING VALUES")
info = pd.DataFrame({
    'Tipe'       : df.dtypes,
    'Non-Null'   : df.notnull().sum(),
    'Null'       : df.isnull().sum(),
    '% Null'     : (df.isnull().mean() * 100).round(2),
    'Unique'     : df.nunique(),
})
print(info.to_string())

# --- 1B. Statistik deskriptif kolom numerik ---
print("\n[1B] STATISTIK DESKRIPTIF")
print(df[['jumlah_terjual', 'harga', 'total_nilai']].describe().round(2).to_string())

# --- 1C. Distribusi per tahun & bulan ---
print("\n[1C] DISTRIBUSI TRANSAKSI PER TAHUN")
print(df.groupby('tahun').agg(
    transaksi_baris = ('nomor_struk', 'count'),
    struk_unik      = ('nomor_struk', 'nunique'),
    total_unit      = ('jumlah_terjual', 'sum'),
    total_revenue   = ('total_nilai', 'sum')
).to_string())

# --- Visualisasi 1: Overview distribusi ---
fig, axes = plt.subplots(2, 2, figsize=(16, 10))
fig.suptitle('EKSPLORASI DATA PENJUALAN — Overview', fontsize=15, fontweight='bold')

# Revenue per bulan
monthly = df.groupby('periode_str')['total_nilai'].sum().reset_index()
axes[0,0].plot(monthly['periode_str'], monthly['total_nilai'],
               color='steelblue', linewidth=2, marker='o', markersize=4)
axes[0,0].fill_between(monthly['periode_str'], monthly['total_nilai'], alpha=0.2, color='steelblue')
axes[0,0].set_title('Revenue Bulanan')
axes[0,0].set_ylabel('Total Revenue (Rp)')
axes[0,0].yaxis.set_major_formatter(mtick.FuncFormatter(RUPIAH))
axes[0,0].tick_params(axis='x', rotation=45)
axes[0,0].grid(axis='y', alpha=0.3)

# Top 10 produk by revenue
top10 = df.groupby('nama_produk')['total_nilai'].sum().nlargest(10)
colors_bar = plt.cm.Blues(np.linspace(0.4, 0.9, 10))
axes[0,1].barh(top10.index[::-1], top10.values[::-1], color=colors_bar)
axes[0,1].set_title('Top 10 Produk (Revenue)')
axes[0,1].set_xlabel('Revenue (Rp)')
axes[0,1].xaxis.set_major_formatter(mtick.FuncFormatter(RUPIAH))
axes[0,1].grid(axis='x', alpha=0.3)

# Distribusi harga
axes[1,0].hist(df['harga'], bins=40, color='coral', edgecolor='white', alpha=0.8)
axes[1,0].set_title('Distribusi Harga Produk (Rp)')
axes[1,0].set_xlabel('Harga (Rp)')
axes[1,0].set_ylabel('Frekuensi')
axes[1,0].xaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f'Rp {x:,.0f}'))
axes[1,0].grid(axis='y', alpha=0.3)

# Distribusi qty
axes[1,1].hist(df['jumlah_terjual'], bins=30, color='mediumseagreen', edgecolor='white', alpha=0.8)
axes[1,1].set_title('Distribusi Jumlah Terjual per Baris')
axes[1,1].set_xlabel('Qty')
axes[1,1].set_ylabel('Frekuensi')
axes[1,1].grid(axis='y', alpha=0.3)

plt.tight_layout()
plt.savefig('output/01_eksplorasi_overview.png', bbox_inches='tight')
plt.show()
print("✓ Disimpan: output/01_eksplorasi_overview.png")


# ╔══════════════════════════════════════════════════════════╗
# ║  BAGIAN 2: ANALISIS KRISIS                              ║
# ╚══════════════════════════════════════════════════════════╝
print("\n" + "=" * 65)
print("  BAGIAN 2: ANALISIS KRISIS PENJUALAN")
print("=" * 65)

monthly_full = df.groupby('periode').agg(
    total_revenue   = ('total_nilai', 'sum'),
    total_unit      = ('jumlah_terjual', 'sum'),
    jumlah_struk    = ('nomor_struk', 'nunique'),
    avg_nilai_struk = ('total_nilai', 'mean'),
).reset_index()
monthly_full['periode_str'] = monthly_full['periode'].astype(str)
monthly_full['pct_change']  = monthly_full['total_revenue'].pct_change() * 100
monthly_full['rolling_3m']  = monthly_full['total_revenue'].rolling(3).mean()
monthly_full['rolling_6m']  = monthly_full['total_revenue'].rolling(6).mean()

# --- 2A. Deteksi krisis: penurunan > 20% MoM ---
print("\n[2A] PERIODE KRISIS (penurunan > 20% MoM)")
krisis = monthly_full[monthly_full['pct_change'] < -20][['periode_str', 'total_revenue', 'pct_change']]
if len(krisis) > 0:
    print(krisis.to_string(index=False))
else:
    print("  Tidak ada penurunan > 20% MoM. Menampilkan 5 terbesar:")
    print(monthly_full.nsmallest(5, 'pct_change')[['periode_str', 'total_revenue', 'pct_change']].to_string(index=False))

# --- 2B. YoY Comparison ---
yoy = df.groupby('tahun')['total_nilai'].sum().reset_index()
yoy['yoy_pct'] = yoy['total_nilai'].pct_change() * 100
print("\n[2B] PERTUMBUHAN REVENUE TAHUNAN (YoY)")
print(yoy.to_string(index=False))

# --- Visualisasi 2 ---
fig, axes = plt.subplots(2, 2, figsize=(16, 10))
fig.suptitle('ANALISIS KRISIS PENJUALAN', fontsize=15, fontweight='bold')

# Tren revenue + MA
ax = axes[0,0]
ax.fill_between(monthly_full['periode_str'], monthly_full['total_revenue'], alpha=0.2, color='steelblue')
ax.plot(monthly_full['periode_str'], monthly_full['total_revenue'],
        color='steelblue', linewidth=2, marker='o', markersize=4, label='Revenue')
ax.plot(monthly_full['periode_str'], monthly_full['rolling_3m'],
        color='orange', linewidth=2.5, linestyle='--', label='MA-3 Bln')
ax.plot(monthly_full['periode_str'], monthly_full['rolling_6m'],
        color='red', linewidth=2, linestyle=':', label='MA-6 Bln')
ax.set_title('Tren Revenue Bulanan + Moving Average')
ax.set_ylabel('Revenue (Rp)')
ax.yaxis.set_major_formatter(mtick.FuncFormatter(RUPIAH))
ax.legend(fontsize=8)
ax.tick_params(axis='x', rotation=45)
ax.grid(axis='y', alpha=0.3)

# % MoM Change
ax = axes[0,1]
colors_mom = ['red' if x < 0 else 'seagreen' for x in monthly_full['pct_change'].fillna(0)]
ax.bar(monthly_full['periode_str'], monthly_full['pct_change'].fillna(0), color=colors_mom, alpha=0.8)
ax.axhline(0, color='black', linewidth=1)
ax.axhline(-20, color='red', linewidth=1.5, linestyle='--', label='Batas Krisis -20%')
ax.set_title('% Perubahan Revenue MoM')
ax.set_ylabel('% Perubahan')
ax.legend(fontsize=8)
ax.tick_params(axis='x', rotation=45)
ax.grid(axis='y', alpha=0.3)

# YoY Revenue
ax = axes[1,0]
bar_colors = ['salmon' if y < 0 else 'steelblue' for y in yoy['yoy_pct'].fillna(1)]
bars = ax.bar(yoy['tahun'].astype(str), yoy['total_nilai'], color=bar_colors, edgecolor='white', width=0.6)
ax.set_title('Total Revenue per Tahun')
ax.set_ylabel('Revenue (Rp)')
ax.yaxis.set_major_formatter(mtick.FuncFormatter(RUPIAH))
for bar, val in zip(bars, yoy['total_nilai']):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() * 1.01,
            f'Rp {val/1e6:.1f}M', ha='center', fontsize=9, fontweight='bold')
ax.grid(axis='y', alpha=0.3)

# YoY % growth
ax = axes[1,1]
colors_yoy = ['salmon' if x < 0 else 'seagreen' for x in yoy['yoy_pct'].fillna(0)]
ax.bar(yoy['tahun'].astype(str), yoy['yoy_pct'].fillna(0), color=colors_yoy, edgecolor='white', width=0.6)
ax.axhline(0, color='black', linewidth=1)
ax.set_title('% Pertumbuhan Revenue YoY')
ax.set_ylabel('% Pertumbuhan')
for i, val in enumerate(yoy['yoy_pct'].fillna(0)):
    ax.text(i, val + (1 if val >= 0 else -2), f'{val:.1f}%', ha='center', fontsize=10, fontweight='bold')
ax.grid(axis='y', alpha=0.3)

plt.tight_layout()
plt.savefig('output/02_analisis_krisis.png', bbox_inches='tight')
plt.show()
print("✓ Disimpan: output/02_analisis_krisis.png")


# ╔══════════════════════════════════════════════════════════╗
# ║  BAGIAN 3: ANALISIS RECOVERY                            ║
# ╚══════════════════════════════════════════════════════════╝
print("\n" + "=" * 65)
print("  BAGIAN 3: ANALISIS PEMULIHAN (RECOVERY)")
print("=" * 65)

# --- 3A. Titik terendah & target recovery ---
idx_min       = monthly_full['total_revenue'].idxmin()
trough        = monthly_full.loc[idx_min]
pre_crisis    = monthly_full.loc[:max(0, idx_min-1), 'total_revenue'].mean()
recovery_rows = monthly_full.loc[idx_min:][monthly_full.loc[idx_min:, 'total_revenue'] >= pre_crisis]

print(f"\n[3A] TITIK TERENDAH")
print(f"  Periode  : {trough['periode_str']}")
print(f"  Revenue  : Rp {trough['total_revenue']:,.0f}")
print(f"  Avg pra-krisis : Rp {pre_crisis:,.0f}")
if len(recovery_rows) > 0:
    rec = recovery_rows.iloc[0]
    durasi = len(monthly_full.loc[idx_min:recovery_rows.index[0]])
    print(f"  Pulih di : {rec['periode_str']} (durasi: {durasi} bulan)")
else:
    print("  ⚠ Belum mencapai level pra-krisis")

# --- 3B. Proyeksi 6 bulan (regresi linear) ---
print(f"\n[3B] PROYEKSI REVENUE 6 BULAN KE DEPAN")
recent12 = monthly_full.tail(12).copy().reset_index(drop=True)
recent12['idx'] = range(len(recent12))
slope, intercept, r_val, p_val, std_err = stats.linregress(recent12['idx'], recent12['total_revenue'])
print(f"  Slope  : Rp {slope:,.0f}/bulan")
print(f"  R²     : {r_val**2:.4f}")
print(f"  Tren   : {'📈 NAIK' if slope > 0 else '📉 TURUN'}")

from dateutil.relativedelta import relativedelta
last_date     = df['tgl_transaksi'].max()
future_months = [last_date + relativedelta(months=i+1) for i in range(6)]
future_idx    = [len(recent12) + i for i in range(6)]
future_rev    = [slope * x + intercept for x in future_idx]
forecast_df   = pd.DataFrame({'periode': [m.strftime('%Y-%m') for m in future_months],
                               'proyeksi': future_rev})
print(forecast_df.to_string(index=False))

# --- Visualisasi 3 ---
fig, axes = plt.subplots(1, 2, figsize=(16, 6))
fig.suptitle('ANALISIS RECOVERY & PROYEKSI', fontsize=15, fontweight='bold')

# Recovery curve
ax = axes[0]
ax.fill_between(monthly_full['periode_str'], monthly_full['total_revenue'], alpha=0.15, color='steelblue')
ax.plot(monthly_full['periode_str'], monthly_full['total_revenue'],
        color='steelblue', linewidth=2, marker='o', markersize=4, label='Revenue')
ax.plot(monthly_full['periode_str'], monthly_full['rolling_3m'],
        color='orange', linewidth=2, linestyle='--', label='MA-3 Bln')
ax.axhline(pre_crisis, color='green', linewidth=2, linestyle=':', label=f'Target Recovery')
ax.axvline(trough['periode_str'], color='red', linewidth=2.5, linestyle='--',
           label=f'Trough ({trough["periode_str"]})')
if len(recovery_rows) > 0:
    ax.axvline(recovery_rows.iloc[0]['periode_str'], color='purple', linewidth=2,
               linestyle='--', label=f'Pulih ({recovery_rows.iloc[0]["periode_str"]})')
ax.set_title('Kurva Recovery Penjualan')
ax.set_ylabel('Revenue (Rp)')
ax.yaxis.set_major_formatter(mtick.FuncFormatter(RUPIAH))
ax.legend(fontsize=8)
ax.tick_params(axis='x', rotation=45)
ax.grid(axis='y', alpha=0.3)

# Proyeksi
ax = axes[1]
ax.plot(recent12['idx'], recent12['total_revenue'],
        color='steelblue', linewidth=2, marker='o', markersize=5, label='Aktual (12 Bln Terakhir)')
ax.plot(future_idx, future_rev,
        color='seagreen', linewidth=2.5, marker='D', markersize=6,
        linestyle='--', label='Proyeksi 6 Bln')
ci = std_err * np.array(future_idx)
ax.fill_between(future_idx, np.array(future_rev)-ci, np.array(future_rev)+ci,
                alpha=0.2, color='seagreen', label='Confidence Interval')
ax.axvline(len(recent12)-1, color='gray', linewidth=1.5, linestyle=':')
all_ticks  = list(recent12['idx']) + future_idx
all_labels = list(recent12['periode_str']) + forecast_df['periode'].tolist()
ax.set_xticks(all_ticks)
ax.set_xticklabels(all_labels, rotation=45, ha='right', fontsize=7)
ax.set_title('Proyeksi Revenue 6 Bulan ke Depan')
ax.set_ylabel('Revenue (Rp)')
ax.yaxis.set_major_formatter(mtick.FuncFormatter(RUPIAH))
ax.legend(fontsize=8)
ax.grid(axis='y', alpha=0.3)

plt.tight_layout()
plt.savefig('output/03_recovery_proyeksi.png', bbox_inches='tight')
plt.show()
print("✓ Disimpan: output/03_recovery_proyeksi.png")


# ╔══════════════════════════════════════════════════════════╗
# ║  BAGIAN 4: ANALISIS PRODUK                              ║
# ╚══════════════════════════════════════════════════════════╝
print("\n" + "=" * 65)
print("  BAGIAN 4: ANALISIS PRODUK")
print("=" * 65)

# --- 4A. Top 10 produk ---
top_rev = df.groupby('nama_produk').agg(
    total_revenue = ('total_nilai', 'sum'),
    total_unit    = ('jumlah_terjual', 'sum'),
    avg_harga     = ('harga', 'mean'),
    frekuensi     = ('nomor_struk', 'count')
).sort_values('total_revenue', ascending=False).head(10).reset_index()

print("\n[4A] TOP 10 PRODUK — REVENUE")
print(top_rev.to_string(index=False))

top_qty = df.groupby('nama_produk')['jumlah_terjual'].sum().nlargest(10).reset_index()
print("\n[4B] TOP 10 PRODUK — UNIT TERJUAL")
print(top_qty.to_string(index=False))

# --- 4B. Analisis ABC ---
abc = df.groupby('nama_produk')['total_nilai'].sum().sort_values(ascending=False).reset_index()
abc['kum_pct'] = abc['total_nilai'].cumsum() / abc['total_nilai'].sum() * 100
abc['kelas']   = pd.cut(abc['kum_pct'], bins=[0,80,95,100],
                         labels=['A','B','C'])
summary_abc = abc.groupby('kelas', observed=True).agg(
    n_produk      = ('nama_produk', 'count'),
    total_revenue = ('total_nilai', 'sum')
)
summary_abc['% produk']  = (summary_abc['n_produk'] / len(abc) * 100).round(1)
summary_abc['% revenue'] = (summary_abc['total_revenue'] / abc['total_nilai'].sum() * 100).round(1)
print("\n[4C] ANALISIS ABC (PARETO)")
print(summary_abc.to_string())

# --- Visualisasi 4 ---
fig, axes = plt.subplots(2, 2, figsize=(16, 12))
fig.suptitle('ANALISIS PRODUK', fontsize=15, fontweight='bold')

# Top 10 Revenue — jumlah warna menyesuaikan jumlah baris aktual
n_rev = len(top_rev)
bars = axes[0,0].barh(top_rev['nama_produk'][::-1], top_rev['total_revenue'][::-1],
                      color=plt.cm.Blues(np.linspace(0.4, 0.9, n_rev)))
axes[0,0].set_title('Top 10 Produk — Revenue')
axes[0,0].set_xlabel('Revenue (Rp)')
axes[0,0].xaxis.set_major_formatter(mtick.FuncFormatter(RUPIAH))
axes[0,0].grid(axis='x', alpha=0.3)

# Top 10 Unit
bars2 = axes[0,1].barh(top_qty['nama_produk'][::-1], top_qty['jumlah_terjual'][::-1],
                       color=plt.cm.Oranges(np.linspace(0.4, 0.9, 10)))
axes[0,1].set_title('Top 10 Produk — Unit Terjual')
axes[0,1].set_xlabel('Unit Terjual')
axes[0,1].grid(axis='x', alpha=0.3)

# Pareto ABC
ax1 = axes[1,0]
ax2 = ax1.twinx()
cmap = {'A': 'steelblue', 'B': 'orange', 'C': 'salmon'}
bar_c = [cmap[k] for k in abc['kelas'].astype(str)]
ax1.bar(range(len(abc)), abc['total_nilai'], color=bar_c, alpha=0.7)
ax2.plot(range(len(abc)), abc['kum_pct'], color='red', linewidth=2)
ax2.axhline(80, color='green', linewidth=1.5, linestyle='--')
ax2.axhline(95, color='orange', linewidth=1.5, linestyle='--')
ax2.set_ylim(0, 105)
ax1.set_title('Kurva Pareto Produk (ABC)')
ax1.set_xlabel('Produk')
ax1.set_ylabel('Revenue per Produk')
ax2.set_ylabel('Kumulatif %')
from matplotlib.patches import Patch
ax1.legend(handles=[Patch(color='steelblue', label='Kelas A'),
                    Patch(color='orange', label='Kelas B'),
                    Patch(color='salmon', label='Kelas C')], fontsize=8)

# Heatmap bulan x harga_bucket
df['harga_bucket'] = pd.cut(df['harga'], bins=5)
heat = df.pivot_table(values='total_nilai', index='bulan',
                      columns='harga_bucket', aggfunc='sum', fill_value=0)
sns.heatmap(heat / 1e6, annot=True, fmt='.1f', cmap='YlOrRd',
            ax=axes[1,1], linewidths=0.5, cbar_kws={'label': 'Revenue (Jt)'})
axes[1,1].set_title('Heatmap Revenue — Bulan x Segmen Harga')
axes[1,1].set_xlabel('Segmen Harga (Rp)')
axes[1,1].set_ylabel('Bulan')
axes[1,1].tick_params(axis='x', rotation=30)

plt.tight_layout()
plt.savefig('output/04_analisis_produk.png', bbox_inches='tight')
plt.show()
print("✓ Disimpan: output/04_analisis_produk.png")


# ╔══════════════════════════════════════════════════════════╗
# ║  BAGIAN 5: ANALISIS WAKTU & POLA MUSIMAN                ║
# ╚══════════════════════════════════════════════════════════╝
print("\n" + "=" * 65)
print("  BAGIAN 5: POLA MUSIMAN & WAKTU")
print("=" * 65)

# Revenue per hari dalam seminggu
by_day = df.groupby('hari')['total_nilai'].sum().reindex(
    ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday'])
by_day.index = ['Sen','Sel','Rab','Kam','Jum','Sab','Min']

# Revenue per kuartal
by_q = df.groupby(['tahun','kuartal'])['total_nilai'].sum().reset_index()
by_q['label'] = by_q['tahun'].astype(str) + ' Q' + by_q['kuartal'].astype(str)

# Revenue per bulan (rata-rata semua tahun) — gunakan index aktual dari data
by_month_avg = df.groupby('bulan')['total_nilai'].mean()
bulan_labels_map = {1:'Jan',2:'Feb',3:'Mar',4:'Apr',5:'Mei',6:'Jun',
                    7:'Jul',8:'Agt',9:'Sep',10:'Okt',11:'Nov',12:'Des'}
month_labels = [bulan_labels_map[b] for b in by_month_avg.index]

print("\n[5A] RATA-RATA REVENUE PER BULAN")
print(by_month_avg.round(0).to_string())
print(f"\n[5B] HARI TERBAIK (Revenue):")
print(by_day.sort_values(ascending=False).head(3).to_string())

# --- Visualisasi 5 ---
fig, axes = plt.subplots(1, 3, figsize=(18, 5))
fig.suptitle('POLA MUSIMAN & WAKTU', fontsize=15, fontweight='bold')

# By day — hanya tampilkan hari yang ada di data
valid_days = by_day.dropna()
axes[0].bar(valid_days.index, valid_days.values, color='mediumslateblue', alpha=0.8, edgecolor='white')
axes[0].set_title('Revenue per Hari dalam Seminggu')
axes[0].set_ylabel('Revenue (Rp)')
axes[0].yaxis.set_major_formatter(mtick.FuncFormatter(RUPIAH))
axes[0].grid(axis='y', alpha=0.3)

# By month (avg) — pakai index aktual bukan hardcode range(1,13)
axes[1].bar(range(len(by_month_avg)), by_month_avg.values, color='coral', alpha=0.8, edgecolor='white')
axes[1].set_xticks(range(len(by_month_avg)))
axes[1].set_xticklabels(month_labels, fontsize=9)
axes[1].set_title('Rata-rata Revenue per Bulan')
axes[1].set_ylabel('Revenue (Rp)')
axes[1].yaxis.set_major_formatter(mtick.FuncFormatter(RUPIAH))
axes[1].grid(axis='y', alpha=0.3)

# By quarter
axes[2].bar(by_q['label'], by_q['total_nilai'], color='steelblue', alpha=0.8, edgecolor='white')
axes[2].set_title('Revenue per Kuartal')
axes[2].set_ylabel('Revenue (Rp)')
axes[2].yaxis.set_major_formatter(mtick.FuncFormatter(RUPIAH))
axes[2].tick_params(axis='x', rotation=45)
axes[2].grid(axis='y', alpha=0.3)

plt.tight_layout()
plt.savefig('output/05_pola_musiman.png', bbox_inches='tight')
plt.show()
print("✓ Disimpan: output/05_pola_musiman.png")


# ╔══════════════════════════════════════════════════════════╗
# ║  RINGKASAN AKHIR                                        ║
# ╚══════════════════════════════════════════════════════════╝
print("\n" + "=" * 65)
print("  RINGKASAN AKHIR")
print("=" * 65)
print(f"""
  Total Transaksi (baris) : {len(df):,}
  Struk Unik              : {df['nomor_struk'].nunique():,}
  Produk Unik             : {df['nama_produk'].nunique():,}
  Rentang Tanggal         : {df['tgl_transaksi'].min().date()} → {df['tgl_transaksi'].max().date()}
  Total Revenue           : Rp {df['total_nilai'].sum():,.0f}
  Avg Revenue / Struk     : Rp {df.groupby('nomor_struk')['total_nilai'].sum().mean():,.0f}
  Produk Terlaris (Rev)   : {top_rev.iloc[0]['nama_produk']} (Rp {top_rev.iloc[0]['total_revenue']:,.0f})
  Tren Saat Ini           : {'📈 NAIK' if slope > 0 else '📉 TURUN'} (slope Rp {slope:,.0f}/bulan)
  Kelas A (Produk Kunci)  : {summary_abc.loc['A','n_produk']} produk ({summary_abc.loc['A','% revenue']}% revenue)
""")

print("=" * 65)
print("  ✅ SEMUA ANALISIS SELESAI!")
print("  📁 Grafik tersimpan di folder: output/")
print("=" * 65)