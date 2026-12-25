# Retail Crisis and Recovery Analysis

Sales analysis of a sharp revenue drop between February and March 2025 (42,446 transaction rows).

## Scope
Exploration, product and category comparison, weekly trends, basket size, anomaly detection (z-score) and six-month recovery scenarios. The scenarios are assumption-based, not a fitted forecast.

## Files
- `hackathon_retail_analysis.ipynb`: full analysis
- `00_master_runner.py`: all analyses in one script
- `01` to `04`: the same work split by topic

## Run
Place `data_penjualan.xlsx` (not included) in the project folder.
```bash
pip install pandas numpy matplotlib seaborn scipy openpyxl matplotlib-venn
python 00_master_runner.py
```
