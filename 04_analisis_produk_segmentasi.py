"""
=============================================================
HACKATHON: Python Retail Crisis & Recovery
SCRIPT 04: Analisis Produk, Segmentasi & Customer Behavior
=============================================================
Kemungkinan soal:
  - Produk terlaris dan paling menguntungkan
  - Analisis ABC (80/20 rule)
  - Segmentasi pelanggan (RFM)
  - Perubahan perilaku beli selama krisis
=============================================================
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
from matplotlib.patches import Patch
import warnings
warnings.filterwarnings('ignore')

FILE_PATH = "data_penjualan.xlsx"

# --- Sesuaikan nama kolom ---
DATE_COL      = 'tanggal'
REVENUE_COL   = 'total_penjualan'
PRODUCT_COL   = 'produk'          # nama produk
CATEGORY_COL  = 'kategori'        # kategori produk
QTY_COL       = 'qty'             # jumlah unit terjual
PROFIT_COL    = 'profit'          # profit (jika ada)
CUST_COL      = 'id_pelanggan'    # ID pelanggan (jika ada)
# ----------------------------

df = pd.read_excel(FILE_PATH)
df[DATE_COL] = pd.to_datetime(df[DATE_COL], errors='coerce')
df['tahun']  = df[DATE_COL].dt.year
df['bulan']  = df[DATE_COL].dt.month
df['periode'] = df[DATE_COL].dt.to_period('M')

print("=" * 60)
print("ANALISIS PRODUK, SEGMENTASI & PERILAKU")
print("=" * 60)

# ══════════════════════════════════════════════════════════
# [A] TOP 10 PRODUK TERLARIS
# ══════════════════════════════════════════════════════════
print(f"\n[A] TOP 10 PRODUK BERDASARKAN REVENUE")
if PRODUCT_COL in df.columns:
    top_products = (df.groupby(PRODUCT_COL)[REVENUE_COL]
                    .sum().sort_values(ascending=False).head(10).reset_index())
    top_products['market_share'] = (top_products[REVENUE_COL] /
                                    top_products[REVENUE_COL].sum() * 100).round(2)
    print(top_products.to_string(index=False))

    # ── Visualisasi A ─────────────────────────────────────
    fig, axes = plt.subplots(1, 2, figsize=(16, 6))
    fig.suptitle('Analisis Produk Terlaris', fontsize=14, fontweight='bold')

    # Bar chart
    bars = axes[0].barh(top_products[PRODUCT_COL][::-1],
                        top_products[REVENUE_COL][::-1],
                        color=plt.cm.Blues(np.linspace(0.4, 0.9, len(top_products))))
    axes[0].set_xlabel('Total Revenue (Rp)')
    axes[0].xaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f'Rp {x/1e6:.1f}M'))
    axes[0].set_title('Top 10 Produk — Revenue')
    for bar, val in zip(bars, top_products[REVENUE_COL][::-1]):
        axes[0].text(bar.get_width() * 1.01, bar.get_y() + bar.get_height()/2,
                     f'Rp {val/1e6:.1f}M', va='center', fontsize=8)

    # Pie chart
    wedges, texts, autotexts = axes[1].pie(
        top_products[REVENUE_COL],
        labels=top_products[PRODUCT_COL],
        autopct='%1.1f%%', startangle=90,
        colors=plt.cm.tab10.colors[:len(top_products)]
    )
    axes[1].set_title('Market Share Top 10 Produk')

    plt.tight_layout()
    plt.savefig('output/H_top_produk.png', dpi=150, bbox_inches='tight')
    plt.show()
    print("  ✓ Grafik disimpan: output/H_top_produk.png")

# ══════════════════════════════════════════════════════════
# [B] ANALISIS ABC (PARETO 80/20)
# ══════════════════════════════════════════════════════════
print(f"\n[B] ANALISIS ABC PRODUK (PARETO 80/20)")
if PRODUCT_COL in df.columns:
    abc = (df.groupby(PRODUCT_COL)[REVENUE_COL]
           .sum().sort_values(ascending=False).reset_index())
    abc['kumulatif']     = abc[REVENUE_COL].cumsum()
    abc['kumulatif_pct'] = abc['kumulatif'] / abc[REVENUE_COL].sum() * 100
    abc['kelas'] = pd.cut(abc['kumulatif_pct'],
                          bins=[0, 80, 95, 100],
                          labels=['A (Top 80%)', 'B (80-95%)', 'C (95-100%)'])

    summary_abc = abc.groupby('kelas', observed=True).agg(
        jumlah_produk=(PRODUCT_COL, 'count'),
        total_revenue=(REVENUE_COL, 'sum')
    )
    summary_abc['% Produk'] = (summary_abc['jumlah_produk'] / len(abc) * 100).round(1)
    summary_abc['% Revenue'] = (summary_abc['total_revenue'] / abc[REVENUE_COL].sum() * 100).round(1)
    print(summary_abc.to_string())

    # ── Visualisasi B ─────────────────────────────────────
    fig, ax1 = plt.subplots(figsize=(14, 6))
    ax2 = ax1.twinx()

    color_map = {'A (Top 80%)': 'steelblue', 'B (80-95%)': 'orange', 'C (95-100%)': 'salmon'}
    bar_colors = [color_map[k] for k in abc['kelas'].astype(str)]
    ax1.bar(range(len(abc)), abc[REVENUE_COL], color=bar_colors, alpha=0.7)
    ax2.plot(range(len(abc)), abc['kumulatif_pct'],
             color='red', linewidth=2.5, label='Kumulatif %')
    ax2.axhline(80, color='green', linewidth=1.5, linestyle='--', label='80%')
    ax2.axhline(95, color='orange', linewidth=1.5, linestyle='--', label='95%')
    ax2.set_ylim(0, 105)
    ax1.set_xlabel('Produk (diurutkan berdasarkan revenue)')
    ax1.set_ylabel('Revenue per Produk (Rp)')
    ax2.set_ylabel('Kumulatif %')
    ax1.set_title('Analisis ABC — Kurva Pareto Produk', fontsize=13, fontweight='bold')
    legend_elements = [
        Patch(facecolor='steelblue', label='Kelas A'),
        Patch(facecolor='orange', label='Kelas B'),
        Patch(facecolor='salmon', label='Kelas C'),
    ]
    ax1.legend(handles=legend_elements, loc='center left')
    ax2.legend(loc='center right')
    plt.tight_layout()
    plt.savefig('output/I_analisis_abc.png', dpi=150, bbox_inches='tight')
    plt.show()
    print("  ✓ Grafik disimpan: output/I_analisis_abc.png")

# ══════════════════════════════════════════════════════════
# [C] HEATMAP PENJUALAN BULAN x KATEGORI
# ══════════════════════════════════════════════════════════
if CATEGORY_COL in df.columns:
    print(f"\n[C] HEATMAP PENJUALAN BULAN x KATEGORI")
    import seaborn as sns

    heat_data = df.pivot_table(
        values=REVENUE_COL, index='bulan', columns=CATEGORY_COL, aggfunc='sum', fill_value=0
    )
    fig, ax = plt.subplots(figsize=(14, 8))
    sns.heatmap(heat_data / 1e6, annot=True, fmt='.1f',
                cmap='YlOrRd', linewidths=0.5, ax=ax,
                cbar_kws={'label': 'Revenue (Juta Rp)'})
    ax.set_title('Heatmap Penjualan per Bulan x Kategori (Juta Rp)', fontsize=13, fontweight='bold')
    ax.set_xlabel('Kategori Produk')
    ax.set_ylabel('Bulan')
    plt.tight_layout()
    plt.savefig('output/J_heatmap_penjualan.png', dpi=150, bbox_inches='tight')
    plt.show()
    print("  ✓ Grafik disimpan: output/J_heatmap_penjualan.png")

# ══════════════════════════════════════════════════════════
# [D] ANALISIS RFM (jika ada data pelanggan)
# ══════════════════════════════════════════════════════════
if CUST_COL in df.columns:
    print(f"\n[D] ANALISIS RFM PELANGGAN")
    snapshot_date = df[DATE_COL].max() + pd.Timedelta(days=1)

    rfm = df.groupby(CUST_COL).agg(
        Recency   = (DATE_COL,    lambda x: (snapshot_date - x.max()).days),
        Frequency = (DATE_COL,    'count'),
        Monetary  = (REVENUE_COL, 'sum')
    ).reset_index()

    # Scoring 1-5
    rfm['R_score'] = pd.qcut(rfm['Recency'],   5, labels=[5,4,3,2,1], duplicates='drop').astype(int)
    rfm['F_score'] = pd.qcut(rfm['Frequency'], 5, labels=[1,2,3,4,5], duplicates='drop').astype(int)
    rfm['M_score'] = pd.qcut(rfm['Monetary'],  5, labels=[1,2,3,4,5], duplicates='drop').astype(int)
    rfm['RFM_score'] = rfm['R_score'].astype(str) + rfm['F_score'].astype(str) + rfm['M_score'].astype(str)
    rfm['RFM_total'] = rfm['R_score'] + rfm['F_score'] + rfm['M_score']

    def segment_rfm(row):
        if row['RFM_total'] >= 12: return 'Champions'
        elif row['RFM_total'] >= 9: return 'Loyal'
        elif row['R_score'] >= 4: return 'Recent Customers'
        elif row['F_score'] >= 4: return 'Frequent Buyers'
        elif row['RFM_total'] <= 5: return 'At Risk'
        else: return 'Potential'

    rfm['Segment'] = rfm.apply(segment_rfm, axis=1)

    seg_summary = rfm.groupby('Segment').agg(
        Jumlah_Pelanggan=('Segment', 'count'),
        Avg_Monetary=('Monetary', 'mean'),
        Avg_Frequency=('Frequency', 'mean')
    ).sort_values('Avg_Monetary', ascending=False)
    print(seg_summary.round(2).to_string())

    # ── Visualisasi D ─────────────────────────────────────
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))
    fig.suptitle('Segmentasi Pelanggan RFM', fontsize=14, fontweight='bold')

    seg_count = rfm['Segment'].value_counts()
    axes[0].pie(seg_count.values, labels=seg_count.index, autopct='%1.1f%%',
                colors=plt.cm.Set3.colors[:len(seg_count)])
    axes[0].set_title('Distribusi Segmen Pelanggan')

    seg_rev = rfm.groupby('Segment')['Monetary'].sum().sort_values(ascending=True)
    axes[1].barh(seg_rev.index, seg_rev.values,
                 color=plt.cm.Set3.colors[:len(seg_rev)])
    axes[1].set_xlabel('Total Revenue (Rp)')
    axes[1].xaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f'Rp {x/1e6:.1f}M'))
    axes[1].set_title('Revenue per Segmen Pelanggan')
    plt.tight_layout()
    plt.savefig('output/K_rfm_segmentasi.png', dpi=150, bbox_inches='tight')
    plt.show()
    print("  ✓ Grafik disimpan: output/K_rfm_segmentasi.png")

print("\n✅ Script 04 selesai.")
