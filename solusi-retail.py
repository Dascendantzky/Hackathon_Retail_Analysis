import warnings
warnings.filterwarnings('ignore')

import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mlxtend.frequent_patterns import apriori, association_rules

# ============================================================
# CONFIG
# ============================================================

INPUT_FILE    = 'data_penjualan.xlsx'
OUTPUT_EXCEL  = 'retail_insight.xlsx'
OUTPUT_INDEX  = 'rising_star_index.png'
OUTPUT_ACTUAL = 'rising_star_actual.png'

ROLLING_WINDOW  = 3
MIN_CONSECUTIVE = 12
MIN_SUPPORT     = 0.01
MIN_LIFT        = 2

# ============================================================
# LOAD DATA
# ============================================================

df = pd.read_excel(INPUT_FILE)
df['tgl_transaksi'] = pd.to_datetime(df['tgl_transaksi'])

# ============================================================
# DAILY SALES AGGREGATION
# ============================================================

daily_df = (
    df.groupby(
        ['kode_produk', 'nama_produk', 'tgl_transaksi'],
        as_index=False
    )['total_nilai']
    .sum()
    .sort_values(['kode_produk', 'tgl_transaksi'])
)

# ============================================================
# MOVING AVERAGE 3 HARI
# min_periods=ROLLING_WINDOW: MA hanya dihitung jika ada 3 hari data
# ============================================================

daily_df['MA_3'] = (
    daily_df
    .groupby('kode_produk')['total_nilai']
    .transform(
        lambda x: x.rolling(
            window=ROLLING_WINDOW,
            min_periods=ROLLING_WINDOW
        ).mean()
    )
)

# ============================================================
# DETECT RISING TREND
# ============================================================

daily_df['prev_ma'] = daily_df.groupby('kode_produk')['MA_3'].shift(1)
daily_df['is_rising'] = daily_df['MA_3'] > daily_df['prev_ma']

# ============================================================
# FIND RISING STAR
# ============================================================

rising_results = []

for kode_produk, group in daily_df.groupby('kode_produk'):

    group = group.sort_values('tgl_transaksi').reset_index(drop=True)

    # Hitung consecutive streak naik
    streak = []
    count = 0
    for val in group['is_rising']:
        count = count + 1 if val else 0
        streak.append(count)

    group['streak'] = streak
    max_streak = int(max(streak))

    if max_streak < MIN_CONSECUTIVE:
        continue

    # Posisi akhir streak terpanjang (first occurrence of max)
    end_pos   = int(pd.Series(streak).idxmax())
    start_pos = end_pos - max_streak + 1

    if start_pos < 0:
        continue

    start_ma = group.loc[start_pos, 'MA_3']
    end_ma   = group.loc[end_pos,   'MA_3']

    if pd.isna(start_ma) or pd.isna(end_ma) or start_ma <= 0:
        continue

    growth_pct  = ((end_ma / start_ma) - 1) * 100
    total_sales = int(df[df['kode_produk'] == kode_produk]['total_nilai'].sum())
    nama_produk = group['nama_produk'].iloc[0]

    rising_results.append({
        'Kode Produk'    : kode_produk,
        'Nama Produk'    : nama_produk,
        'Growth %'       : round(growth_pct, 2),
        'Total Penjualan': total_sales,
    })

# ============================================================
# RISING STAR REPORT — sorted by Growth % descending
# ============================================================

rising_report = pd.DataFrame(rising_results)

if not rising_report.empty:
    rising_report = (
        rising_report
        .sort_values('Growth %', ascending=False)
        .reset_index(drop=True)
    )

print("=== RISING STAR ===")
print(rising_report.to_string())

# ============================================================
# APRIORI — POTENTIAL PACKAGING
# ============================================================

basket = (
    df.groupby(['nomor_struk', 'nama_produk'])
    .size()
    .unstack(fill_value=0)
    .astype(bool)
)

frequent_itemsets = apriori(
    basket,
    min_support=MIN_SUPPORT,
    use_colnames=True
)

rules = association_rules(
    frequent_itemsets,
    metric='lift',
    min_threshold=1
)

# ============================================================
# FILTER RULES
# ============================================================

rising_products = set(rising_report['Nama Produk']) if not rising_report.empty else set()

filtered_rules = []

for _, row in rules.iterrows():
    ant = set(row['antecedents'])
    con = set(row['consequents'])
    has_rising = bool(ant & rising_products) or bool(con & rising_products)

    # Exclude 2->2 rules (antecedents >= 2 AND consequents >= 2)
    is_2to2 = len(ant) >= 2 and len(con) >= 2
    if has_rising and row['lift'] >= MIN_LIFT and not is_2to2:
        filtered_rules.append({
            'Jika Membeli' : ', '.join(sorted(ant, reverse=True)),
            'Maka Membeli' : ', '.join(sorted(con, reverse=True)),
            'Jumlah Invoice': int(row['support'] * basket.shape[0]),
            'Support'      : round(row['support'],    2),
            'Confidence'   : round(row['confidence'], 2),
            'Lift'         : round(row['lift'],        2),
            # raw values untuk sort akurat
            '_lift_raw'    : row['lift'],
            '_sup_raw'     : row['support'],
            '_conf_raw'    : row['confidence'],
        })

packaging_report = pd.DataFrame(filtered_rules)

if not packaging_report.empty:
    packaging_report = (
        packaging_report
        .sort_values(
            by=['_lift_raw', '_sup_raw', '_conf_raw'],
            ascending=False,
            kind='stable'
        )
        .drop(columns=['_lift_raw', '_sup_raw', '_conf_raw'])
        .reset_index(drop=True)
    )

print("\n=== POTENTIAL PACKAGING ===")
print(packaging_report.to_string())

# ============================================================
# EXPORT EXCEL
# ============================================================

with pd.ExcelWriter(OUTPUT_EXCEL, engine='openpyxl') as writer:
    rising_report.to_excel(
        writer, sheet_name='Rising Star', index=False
    )
    packaging_report.to_excel(
        writer, sheet_name='Potential Packaging', index=False
    )
    # Paksa Growth % selalu float agar 700 tidak jadi integer 700 di Excel
    ws_rs = writer.sheets['Rising Star']
    for row in ws_rs.iter_rows(min_row=2, min_col=3, max_col=3):
        for cell in row:
            if cell.value is not None:
                cell.value = float(cell.value)
                cell.number_format = '0.00'

print(f"\nExcel saved: {OUTPUT_EXCEL}")

# ============================================================
# PREPARE VISUALIZATION DATA
# ============================================================

if not rising_report.empty:

    rising_codes = rising_report['Kode Produk'].tolist()
    plot_df = daily_df[daily_df['kode_produk'].isin(rising_codes)].copy()

    # Normalisasi Base 100 — gunakan first valid MA
    def normalize_base100(x):
        valid = x.dropna()
        if valid.empty or valid.iloc[0] <= 0:
            return x
        return (x / valid.iloc[0]) * 100

    plot_df['Normalized'] = (
        plot_df
        .groupby('kode_produk')['MA_3']
        .transform(normalize_base100)
    )

    # Top 3 produk berdasarkan total penjualan
    top3_sales = (
        df.groupby(['kode_produk', 'nama_produk'])['total_nilai']
        .sum()
        .reset_index()
        .sort_values('total_nilai', ascending=False)
        .head(3)
    )
    top3_codes = top3_sales['kode_produk'].tolist()

    top3_plot_df = daily_df[daily_df['kode_produk'].isin(top3_codes)].copy()
    top3_plot_df['Normalized'] = (
        top3_plot_df
        .groupby('kode_produk')['MA_3']
        .transform(normalize_base100)
    )

    # Color & rank mapping (urut Growth % tertinggi)
    sorted_report = rising_report.sort_values('Growth %', ascending=False)

    custom_palette = [
        '#FFD700',  # Gold
        '#C0C0C0',  # Silver
        '#CD7F32',  # Bronze
        '#2ecc71',  # Emerald Green
        '#3498db',  # Blue
        '#9b59b6',  # Purple
        '#e74c3c',  # Red
        '#34495e',  # Dark Blue Grey
    ]
    default_color = '#95a5a6'

    color_mapping = {}
    rank_mapping  = {}

    for i, row in enumerate(sorted_report.itertuples()):
        kode = row._1  # Kode Produk
        color_mapping[kode] = custom_palette[i] if i < len(custom_palette) else default_color
        rank_mapping[kode]  = i + 1

    grey_colors = ['#B0B0B0', '#909090', '#707070']

    font_title = {
        'family': 'sans-serif',
        'color' : 'black',
        'weight': 'bold',
        'size'  : 16
    }
    font_label = {
        'family': 'sans-serif',
        'weight': 'normal',
        'size'  : 12
    }

    def sort_legend(handles, labels):
        top_items    = [(h, l) for h, l in zip(handles, labels) if l.startswith('Top Sales')]
        rising_items = [(h, l) for h, l in zip(handles, labels) if not l.startswith('Top Sales')]
        rising_items = sorted(
            rising_items,
            key=lambda x: int(x[1].split(':')[0].split()[1])
        )
        combined = top_items + rising_items
        return [x[0] for x in combined], [x[1] for x in combined]

    # ==========================================================
    # GRAFIK 1: RISING STAR INDEX (Normalisasi Base 100)
    # ==========================================================

    fig = plt.figure(figsize=(15, 8), dpi=100)
    ax  = fig.add_subplot(111)

    for idx, (kode_produk, group) in enumerate(top3_plot_df.groupby('kode_produk')):
        nama_produk = group['nama_produk'].iloc[0]
        grey_color  = grey_colors[idx] if idx < len(grey_colors) else '#808080'
        ax.plot(
            group['tgl_transaksi'], group['Normalized'],
            linestyle='--', linewidth=2, marker='o', markersize=3,
            color=grey_color, alpha=0.7,
            label=f'Top Sales: {nama_produk}'
        )

    for kode_produk, group in plot_df.groupby('kode_produk'):
        nama_produk = group['nama_produk'].iloc[0]
        line_color  = color_mapping.get(kode_produk, default_color)
        rank        = rank_mapping.get(kode_produk, '?')
        ax.plot(
            group['tgl_transaksi'], group['Normalized'],
            marker='o', markersize=4, linewidth=2.5,
            color=line_color,
            label=f'Rank {rank}: {nama_produk}'
        )

    ax.set_title(
        'ANALISIS PERTUMBUHAN RELATIF PRODUK RISING STAR\n'
        '(Dengan Benchmark Top 3 Total Penjualan)',
        fontdict=font_title, pad=20
    )
    ax.set_xlabel('Periode Tanggal', fontdict=font_label, labelpad=10)
    ax.set_ylabel('Indeks Pertumbuhan (Base 100)', fontdict=font_label, labelpad=10)
    ax.grid(True, linestyle='--', linewidth=0.5, alpha=0.5)
    ax.axhline(y=100, color='black', linestyle='-', linewidth=1, alpha=0.5)
    plt.xticks(rotation=45, ha='right', fontsize=10)
    plt.yticks(fontsize=10)

    h, l = ax.get_legend_handles_labels()
    fh, fl = sort_legend(h, l)
    ax.legend(
        fh, fl,
        title='Kategori Produk', title_fontsize=12, fontsize=10,
        bbox_to_anchor=(1.02, 1), loc='upper left',
        borderaxespad=0, frameon=True, shadow=True
    )

    plt.tight_layout()
    plt.savefig(OUTPUT_INDEX, bbox_inches='tight')
    plt.close()
    print(f"Index chart saved: {OUTPUT_INDEX}")

    # ==========================================================
    # GRAFIK 2: RISING STAR ACTUAL (Nilai Penjualan Asli)
    # ==========================================================

    fig2 = plt.figure(figsize=(15, 8), dpi=100)
    ax2  = fig2.add_subplot(111)

    for idx, (kode_produk, group) in enumerate(top3_plot_df.groupby('kode_produk')):
        nama_produk = group['nama_produk'].iloc[0]
        grey_color  = grey_colors[idx] if idx < len(grey_colors) else '#808080'
        ax2.plot(
            group['tgl_transaksi'], group['total_nilai'],
            linestyle='--', linewidth=2, marker='o', markersize=3,
            color=grey_color, alpha=0.7,
            label=f'Top Sales: {nama_produk}'
        )

    for kode_produk, group in plot_df.groupby('kode_produk'):
        nama_produk = group['nama_produk'].iloc[0]
        line_color  = color_mapping.get(kode_produk, default_color)
        rank        = rank_mapping.get(kode_produk, '?')
        ax2.plot(
            group['tgl_transaksi'], group['total_nilai'],
            marker='o', markersize=4, linewidth=2.5,
            color=line_color,
            label=f'Rank {rank}: {nama_produk}'
        )

    ax2.set_title(
        'ANALISIS NILAI PENJUALAN PRODUK RISING STAR\n'
        '(Nilai Penjualan Asli)',
        fontdict=font_title, pad=20
    )
    ax2.set_xlabel('Periode Tanggal', fontdict=font_label, labelpad=10)
    ax2.set_ylabel('Total Nilai Penjualan', fontdict=font_label, labelpad=10)
    ax2.grid(True, linestyle='--', linewidth=0.5, alpha=0.5)
    plt.xticks(rotation=45, ha='right', fontsize=10)
    plt.yticks(fontsize=10)

    h2, l2 = ax2.get_legend_handles_labels()
    fh2, fl2 = sort_legend(h2, l2)
    ax2.legend(
        fh2, fl2,
        title='Kategori Produk', title_fontsize=12, fontsize=10,
        bbox_to_anchor=(1.02, 1), loc='upper left',
        borderaxespad=0, frameon=True, shadow=True
    )

    plt.tight_layout()
    plt.savefig(OUTPUT_ACTUAL, bbox_inches='tight')
    plt.close()
    print(f"Actual chart saved: {OUTPUT_ACTUAL}")

else:
    print("Tidak ada Rising Star yang memenuhi kriteria.")

print("\nDONE")
