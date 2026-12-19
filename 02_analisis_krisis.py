"""
=============================================================
HACKATHON: Python Retail Crisis & Recovery
SCRIPT 02: Analisis Krisis Penjualan
=============================================================
Kemungkinan soal:
  - Identifikasi periode krisis (penurunan signifikan)
  - Hitung % penurunan revenue YoY / MoM
  - Produk / wilayah paling terdampak
  - Deteksi anomali penjualan
=============================================================
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import warnings
warnings.filterwarnings('ignore')

FILE_PATH = "data_penjualan.xlsx"

# ── Load & Prep ───────────────────────────────────────────
df = pd.read_excel(FILE_PATH)

# --- Sesuaikan nama kolom ini dengan dataset Anda ---
DATE_COL    = 'tanggal'        # kolom tanggal transaksi
REVENUE_COL = 'total_penjualan'  # kolom nilai penjualan
PRODUCT_COL = 'kategori'       # kolom kategori/produk
REGION_COL  = 'wilayah'        # kolom wilayah/toko
# --- Sesuaikan di atas ---

df[DATE_COL] = pd.to_datetime(df[DATE_COL], errors='coerce')
df['tahun']  = df[DATE_COL].dt.year
df['bulan']  = df[DATE_COL].dt.month
df['periode'] = df[DATE_COL].dt.to_period('M')

print("=" * 60)
print("ANALISIS KRISIS PENJUALAN")
print("=" * 60)

# ══════════════════════════════════════════════════════════
# [A] TREN REVENUE BULANAN & DETEKSI PERIODE KRISIS
# ══════════════════════════════════════════════════════════
monthly = df.groupby('periode')[REVENUE_COL].sum().reset_index()
monthly['periode_str'] = monthly['periode'].astype(str)
monthly['pct_change']  = monthly[REVENUE_COL].pct_change() * 100
monthly['rolling_3m']  = monthly[REVENUE_COL].rolling(3).mean()

# Definisi krisis: penurunan > 20% MoM atau 2 bulan berturut-turut turun
monthly['is_crisis'] = monthly['pct_change'] < -20
crisis_periods = monthly[monthly['is_crisis']]

print(f"\n[A] PERIODE KRISIS (penurunan >20% MoM)")
if len(crisis_periods) > 0:
    print(crisis_periods[['periode_str', REVENUE_COL, 'pct_change']].to_string(index=False))
else:
    print("  Tidak ada penurunan > 20% MoM. Coba turunkan threshold.")

# ── Visualisasi A ─────────────────────────────────────────
fig, axes = plt.subplots(2, 1, figsize=(14, 10))
fig.suptitle('Analisis Tren & Krisis Penjualan', fontsize=16, fontweight='bold')

ax1 = axes[0]
ax1.fill_between(monthly['periode_str'], monthly[REVENUE_COL],
                 alpha=0.3, color='steelblue')
ax1.plot(monthly['periode_str'], monthly[REVENUE_COL],
         color='steelblue', linewidth=2, marker='o', markersize=4, label='Revenue Bulanan')
ax1.plot(monthly['periode_str'], monthly['rolling_3m'],
         color='orange', linewidth=2, linestyle='--', label='MA-3 Bulan')
# Tandai periode krisis
for _, row in crisis_periods.iterrows():
    ax1.axvline(x=row['periode_str'], color='red', alpha=0.4, linewidth=2)
ax1.set_title('Revenue Bulanan & Periode Krisis (garis merah)')
ax1.set_ylabel('Total Penjualan (Rp)')
ax1.yaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f'Rp {x:,.0f}'))
ax1.legend()
ax1.tick_params(axis='x', rotation=45)
ax1.grid(axis='y', alpha=0.3)

ax2 = axes[1]
colors = ['red' if x < 0 else 'green' for x in monthly['pct_change'].fillna(0)]
ax2.bar(monthly['periode_str'], monthly['pct_change'].fillna(0),
        color=colors, alpha=0.7)
ax2.axhline(y=0, color='black', linewidth=1)
ax2.axhline(y=-20, color='red', linewidth=1.5, linestyle='--', label='Threshold Krisis -20%')
ax2.set_title('% Perubahan Revenue MoM')
ax2.set_ylabel('% Perubahan')
ax2.legend()
ax2.tick_params(axis='x', rotation=45)
ax2.grid(axis='y', alpha=0.3)

plt.tight_layout()
plt.savefig('output/A_tren_krisis.png', dpi=150, bbox_inches='tight')
plt.show()
print("  ✓ Grafik disimpan: output/A_tren_krisis.png")

# ══════════════════════════════════════════════════════════
# [B] ANALISIS YoY (Year-over-Year)
# ══════════════════════════════════════════════════════════
yoy = df.groupby('tahun')[REVENUE_COL].sum().reset_index()
yoy['yoy_pct'] = yoy[REVENUE_COL].pct_change() * 100

print(f"\n[B] PERTUMBUHAN REVENUE TAHUNAN (YoY)")
print(yoy.to_string(index=False))

# ── Visualisasi B ─────────────────────────────────────────
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
fig.suptitle('Perbandingan Revenue Tahunan (YoY)', fontsize=14, fontweight='bold')

colors_bar = ['salmon' if y < 0 else 'steelblue' for y in yoy['yoy_pct'].fillna(0)]
axes[0].bar(yoy['tahun'].astype(str), yoy[REVENUE_COL], color='steelblue', edgecolor='white')
axes[0].set_title('Total Revenue per Tahun')
axes[0].set_ylabel('Revenue (Rp)')
axes[0].yaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f'Rp {x/1e6:.1f}M'))

axes[1].bar(yoy['tahun'].astype(str), yoy['yoy_pct'].fillna(0), color=colors_bar, edgecolor='white')
axes[1].axhline(0, color='black', linewidth=1)
axes[1].set_title('% Perubahan YoY')
axes[1].set_ylabel('% Perubahan')

plt.tight_layout()
plt.savefig('output/B_yoy_comparison.png', dpi=150, bbox_inches='tight')
plt.show()
print("  ✓ Grafik disimpan: output/B_yoy_comparison.png")

# ══════════════════════════════════════════════════════════
# [C] PRODUK / KATEGORI PALING TERDAMPAK KRISIS
# ══════════════════════════════════════════════════════════
if PRODUCT_COL in df.columns and 'tahun' in df.columns:
    # Pivot: revenue per kategori per tahun
    pivot_cat = df.pivot_table(
        values=REVENUE_COL, index=PRODUCT_COL, columns='tahun',
        aggfunc='sum', fill_value=0
    )
    years = sorted(df['tahun'].unique())
    if len(years) >= 2:
        pivot_cat['penurunan'] = pivot_cat[years[-1]] - pivot_cat[years[-2]]
        pivot_cat['pct_turun'] = (pivot_cat['penurunan'] / pivot_cat[years[-2]] * 100).round(2)
        pivot_cat = pivot_cat.sort_values('penurunan')

        print(f"\n[C] KATEGORI PALING TERDAMPAK KRISIS ({years[-2]} vs {years[-1]})")
        print(pivot_cat[['penurunan', 'pct_turun']].head(10).to_string())

        # ── Visualisasi C ────────────────────────────────
        fig, ax = plt.subplots(figsize=(12, 6))
        top_affected = pivot_cat.head(10)
        colors_c = ['red' if x < 0 else 'green' for x in top_affected['pct_turun']]
        bars = ax.barh(top_affected.index, top_affected['pct_turun'], color=colors_c, alpha=0.8)
        ax.axvline(0, color='black', linewidth=1)
        ax.set_xlabel('% Perubahan Revenue')
        ax.set_title(f'Kategori Produk Paling Terdampak ({years[-2]} vs {years[-1]})')
        for bar, val in zip(bars, top_affected['pct_turun']):
            ax.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height()/2,
                    f'{val:.1f}%', va='center', fontsize=9)
        plt.tight_layout()
        plt.savefig('output/C_kategori_terdampak.png', dpi=150, bbox_inches='tight')
        plt.show()
        print("  ✓ Grafik disimpan: output/C_kategori_terdampak.png")

# ══════════════════════════════════════════════════════════
# [D] WILAYAH PALING TERDAMPAK
# ══════════════════════════════════════════════════════════
if REGION_COL in df.columns:
    pivot_reg = df.pivot_table(
        values=REVENUE_COL, index=REGION_COL, columns='tahun',
        aggfunc='sum', fill_value=0
    )
    years = sorted(df['tahun'].unique())
    if len(years) >= 2:
        pivot_reg['penurunan'] = pivot_reg[years[-1]] - pivot_reg[years[-2]]
        pivot_reg['pct_turun'] = (pivot_reg['penurunan'] / pivot_reg[years[-2]] * 100).round(2)
        pivot_reg = pivot_reg.sort_values('penurunan')

        print(f"\n[D] WILAYAH PALING TERDAMPAK")
        print(pivot_reg[['penurunan', 'pct_turun']].to_string())

        # ── Visualisasi D ────────────────────────────────
        fig, ax = plt.subplots(figsize=(12, 5))
        colors_d = ['red' if x < 0 else 'green' for x in pivot_reg['pct_turun']]
        ax.bar(pivot_reg.index, pivot_reg['pct_turun'], color=colors_d, alpha=0.8, edgecolor='white')
        ax.axhline(0, color='black', linewidth=1)
        ax.set_ylabel('% Perubahan Revenue')
        ax.set_title(f'Dampak Krisis per Wilayah ({years[-2]} vs {years[-1]})')
        ax.tick_params(axis='x', rotation=45)
        for i, (val) in enumerate(pivot_reg['pct_turun']):
            ax.text(i, val + (1 if val >= 0 else -2), f'{val:.1f}%',
                    ha='center', fontsize=8)
        plt.tight_layout()
        plt.savefig('output/D_wilayah_terdampak.png', dpi=150, bbox_inches='tight')
        plt.show()
        print("  ✓ Grafik disimpan: output/D_wilayah_terdampak.png")

# ══════════════════════════════════════════════════════════
# [E] DETEKSI ANOMALI (IQR Method)
# ══════════════════════════════════════════════════════════
print(f"\n[E] DETEKSI ANOMALI PENJUALAN (IQR Method)")
Q1 = monthly[REVENUE_COL].quantile(0.25)
Q3 = monthly[REVENUE_COL].quantile(0.75)
IQR = Q3 - Q1
lower = Q1 - 1.5 * IQR
upper = Q3 + 1.5 * IQR

anomali = monthly[(monthly[REVENUE_COL] < lower) | (monthly[REVENUE_COL] > upper)]
print(f"  Batas bawah : Rp {lower:,.0f}")
print(f"  Batas atas  : Rp {upper:,.0f}")
print(f"  Anomali ditemukan: {len(anomali)} periode")
if len(anomali) > 0:
    print(anomali[['periode_str', REVENUE_COL]].to_string(index=False))

print("\n✅ Script 02 selesai.")
