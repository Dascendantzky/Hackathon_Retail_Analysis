"""
=============================================================
HACKATHON: Python Retail Crisis & Recovery
SCRIPT 03: Analisis Pemulihan (Recovery)
=============================================================
Kemungkinan soal:
  - Kapan bisnis mulai pulih?
  - Berapa lama waktu recovery?
  - Produk/wilayah mana yang pulih lebih cepat?
  - Proyeksi revenue ke depan
=============================================================
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

FILE_PATH = "data_penjualan.xlsx"

# --- Sesuaikan nama kolom ---
DATE_COL    = 'tanggal'
REVENUE_COL = 'total_penjualan'
PRODUCT_COL = 'kategori'
REGION_COL  = 'wilayah'
# ----------------------------

df = pd.read_excel(FILE_PATH)
df[DATE_COL] = pd.to_datetime(df[DATE_COL], errors='coerce')
df['tahun']   = df[DATE_COL].dt.year
df['bulan']   = df[DATE_COL].dt.month
df['periode'] = df[DATE_COL].dt.to_period('M')

monthly = df.groupby('periode')[REVENUE_COL].sum().reset_index()
monthly['periode_str']  = monthly['periode'].astype(str)
monthly['pct_change']   = monthly[REVENUE_COL].pct_change() * 100
monthly['rolling_3m']   = monthly[REVENUE_COL].rolling(3).mean()
monthly['idx']          = range(len(monthly))

print("=" * 60)
print("ANALISIS PEMULIHAN (RECOVERY)")
print("=" * 60)

# ══════════════════════════════════════════════════════════
# [A] IDENTIFIKASI TITIK TERENDAH & AWAL RECOVERY
# ══════════════════════════════════════════════════════════
idx_min = monthly[REVENUE_COL].idxmin()
trough  = monthly.loc[idx_min]
pre_crisis_avg = monthly.loc[:idx_min, REVENUE_COL].mean()
recovery_target = pre_crisis_avg  # target = rata-rata sebelum krisis

print(f"\n[A] TITIK TERENDAH & RECOVERY")
print(f"  Periode terendah : {trough['periode_str']}")
print(f"  Revenue terendah : Rp {trough[REVENUE_COL]:,.0f}")
print(f"  Rata-rata pra-krisis : Rp {pre_crisis_avg:,.0f}")

# Cari kapan revenue kembali ke level pra-krisis
recovery_row = monthly.loc[idx_min:][monthly.loc[idx_min:, REVENUE_COL] >= recovery_target]
if len(recovery_row) > 0:
    recovery_period = recovery_row.iloc[0]['periode_str']
    months_to_recover = len(monthly.loc[idx_min:recovery_row.index[0]])
    print(f"  Periode recovery   : {recovery_period}")
    print(f"  Durasi recovery    : {months_to_recover} bulan")
else:
    print("  ⚠️  Belum mencapai level pra-krisis.")

# ── Visualisasi A ─────────────────────────────────────────
fig, ax = plt.subplots(figsize=(14, 6))
ax.fill_between(monthly['periode_str'], monthly[REVENUE_COL],
                alpha=0.15, color='steelblue')
ax.plot(monthly['periode_str'], monthly[REVENUE_COL'],
        color='steelblue', linewidth=2, marker='o', markersize=4, label='Revenue')
ax.plot(monthly['periode_str'], monthly['rolling_3m'],
        color='orange', linewidth=2.5, linestyle='--', label='MA-3 Bulan')
ax.axhline(y=pre_crisis_avg, color='green', linewidth=2,
           linestyle=':', label=f'Target Recovery (Rp {pre_crisis_avg:,.0f})')
ax.axvline(x=trough['periode_str'], color='red', linewidth=2.5,
           linestyle='--', label=f'Titik Terendah ({trough["periode_str"]})')
if len(recovery_row) > 0:
    ax.axvline(x=recovery_period, color='purple', linewidth=2.5,
               linestyle='--', label=f'Pulih ({recovery_period})')
ax.set_title('Kurva Recovery Penjualan', fontsize=14, fontweight='bold')
ax.set_ylabel('Revenue (Rp)')
ax.yaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f'Rp {x/1e6:.1f}M'))
ax.legend(loc='lower right')
ax.tick_params(axis='x', rotation=45)
ax.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig('output/E_recovery_curve.png', dpi=150, bbox_inches='tight')
plt.show()
print("  ✓ Grafik disimpan: output/E_recovery_curve.png")

# ══════════════════════════════════════════════════════════
# [B] PROYEKSI REVENUE (Linear Regression + Trend)
# ══════════════════════════════════════════════════════════
print(f"\n[B] PROYEKSI REVENUE 6 BULAN KE DEPAN")

# Pakai data 12 bulan terakhir untuk proyeksi
recent = monthly.tail(12).copy().reset_index(drop=True)
recent['idx'] = range(len(recent))

slope, intercept, r2, p_val, std_err = stats.linregress(recent['idx'], recent[REVENUE_COL])
print(f"  Slope    : {slope:,.0f} per bulan")
print(f"  R²       : {r2:.4f}")
print(f"  Tren     : {'📈 NAIK' if slope > 0 else '📉 TURUN'}")

# Buat proyeksi 6 bulan
from dateutil.relativedelta import relativedelta

last_period = df[DATE_COL].max()
future_months = [last_period + relativedelta(months=i+1) for i in range(6)]
future_idx    = [len(recent) + i for i in range(6)]
future_rev    = [slope * x + intercept for x in future_idx]

forecast_df = pd.DataFrame({
    'periode'       : [m.strftime('%Y-%m') for m in future_months],
    'proyeksi_rev'  : future_rev
})
print(f"\n  Proyeksi 6 Bulan Ke Depan:")
print(forecast_df.to_string(index=False))

# ── Visualisasi B ─────────────────────────────────────────
fig, ax = plt.subplots(figsize=(14, 6))
ax.plot(recent['idx'], recent[REVENUE_COL],
        color='steelblue', linewidth=2, marker='o', markersize=5, label='Revenue Aktual')
ax.plot(future_idx, future_rev,
        color='green', linewidth=2.5, marker='D', markersize=6,
        linestyle='--', label='Proyeksi (6 Bulan)')

# Confidence interval (±1 std)
ci = std_err * np.array(future_idx)
ax.fill_between(future_idx,
                np.array(future_rev) - ci,
                np.array(future_rev) + ci,
                alpha=0.2, color='green', label='Confidence Interval')

ticks = list(recent['idx']) + future_idx
labels = list(recent['periode_str']) + forecast_df['periode'].tolist()
ax.set_xticks(ticks)
ax.set_xticklabels(labels, rotation=45, ha='right', fontsize=8)
ax.axvline(x=len(recent) - 1, color='gray', linestyle=':', linewidth=1.5)
ax.set_title('Proyeksi Revenue 6 Bulan ke Depan', fontsize=14, fontweight='bold')
ax.set_ylabel('Revenue (Rp)')
ax.yaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f'Rp {x/1e6:.1f}M'))
ax.legend()
ax.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig('output/F_proyeksi_revenue.png', dpi=150, bbox_inches='tight')
plt.show()
print("  ✓ Grafik disimpan: output/F_proyeksi_revenue.png")

# ══════════════════════════════════════════════════════════
# [C] RECOVERY RATE PER KATEGORI PRODUK
# ══════════════════════════════════════════════════════════
if PRODUCT_COL in df.columns:
    print(f"\n[C] RECOVERY RATE PER KATEGORI PRODUK")
    years = sorted(df['tahun'].unique())
    if len(years) >= 3:
        y0, y1, y2 = years[-3], years[-2], years[-1]   # baseline, krisis, recovery
        cat_rev = df.groupby([PRODUCT_COL, 'tahun'])[REVENUE_COL].sum().reset_index()
        cat_pivot = cat_rev.pivot(index=PRODUCT_COL, columns='tahun', values=REVENUE_COL).fillna(0)

        if y0 in cat_pivot.columns and y1 in cat_pivot.columns and y2 in cat_pivot.columns:
            cat_pivot['drop_pct']     = (cat_pivot[y1] - cat_pivot[y0]) / cat_pivot[y0] * 100
            cat_pivot['recovery_pct'] = (cat_pivot[y2] - cat_pivot[y1]) / cat_pivot[y1].replace(0, np.nan) * 100
            cat_pivot = cat_pivot.sort_values('recovery_pct', ascending=False)

            print(cat_pivot[['drop_pct', 'recovery_pct']].round(2).to_string())

            # ── Visualisasi C ─────────────────────────────
            fig, ax = plt.subplots(figsize=(12, 6))
            x = range(len(cat_pivot))
            width = 0.35
            bars1 = ax.bar([i - width/2 for i in x], cat_pivot['drop_pct'],
                           width, label=f'Penurunan {y0}→{y1}', color='salmon', alpha=0.8)
            bars2 = ax.bar([i + width/2 for i in x], cat_pivot['recovery_pct'],
                           width, label=f'Recovery {y1}→{y2}', color='seagreen', alpha=0.8)
            ax.axhline(0, color='black', linewidth=1)
            ax.set_xticks(list(x))
            ax.set_xticklabels(cat_pivot.index, rotation=45, ha='right')
            ax.set_ylabel('% Perubahan')
            ax.set_title('Perbandingan Drop vs Recovery per Kategori Produk', fontsize=13, fontweight='bold')
            ax.legend()
            plt.tight_layout()
            plt.savefig('output/G_recovery_per_kategori.png', dpi=150, bbox_inches='tight')
            plt.show()
            print("  ✓ Grafik disimpan: output/G_recovery_per_kategori.png")

print("\n✅ Script 03 selesai.")
