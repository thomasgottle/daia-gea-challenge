import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path

"""
Summary of notebook:
1.  **Loads Curated Data**: Reads the cleaned Layer 4
2.  **Statistical Summary**: Generates a detailed text table showing Mean, Standard Deviation, Min, Max, 
3.  **Visual Distribution Analysis**:
"""

# ---------------------------------------------------------
# 1. SETUP & LOAD
# ---------------------------------------------------------
CURRENT_FILE = Path(__file__).resolve()
PROJECT_ROOT = CURRENT_FILE.parents[3]
DATA_DIR = PROJECT_ROOT / "data"

input_path = DATA_DIR / "03_curated" / "gpr_ppr_curated_layer_4_clean.parquet"
print(f"Loading data from: {input_path}")
df_ready = pd.read_parquet(input_path)

# Create working copy
df = df_ready.copy()

all_kpis = [
    "CostCenterCost",
    "EnergyCost",
    "SickLeave(%)",
    "CostOfWorkforceFactorized"
]

# ---------------------------------------------------------
# 2. STATISTIC TABLE GENERATION
# ---------------------------------------------------------
print("\n" + "=" * 130)
print("2. STATISTICAL SUMMARY TABLE")
print("=" * 130)

# Print Header
print(
    f"{'KPI Name':<27} | {'Mean (Ø)':<12} | {'StdDev':<12} | {'Min':<12} | {'25% (Q1)':<10} | {'50% (Med)':<10} | {'75% (Q3)':<10} | {'Max':<12}")
print("-" * 130)

# Loop through columns for the Table
for col_name in all_kpis:
    if col_name in df.columns:
        # Preparation: Convert to numeric, handle errors
        series = pd.to_numeric(df[col_name], errors='coerce').dropna()

        if series.empty:
            print(f"{col_name:<27} | EMPTY / ALL NAN")
            continue

        # Calculation
        val_mean = series.mean()
        val_std = series.std()
        val_min = series.min()
        val_max = series.max()
        val_25 = series.quantile(0.25)
        val_50 = series.quantile(0.50)
        val_75 = series.quantile(0.75)


        # Formatting Helper (comma for thousands, 2 decimals)
        def fmt(x):
            return f"{x:,.2f}" if pd.notna(x) else "Nan"


        # Print Row
        print(
            f"{col_name:<27} | {fmt(val_mean):<12} | {fmt(val_std):<12} | {fmt(val_min):<12} | {fmt(val_25):<10} | {fmt(val_50):<10} | {fmt(val_75):<10} | {fmt(val_max):<12}")

    else:
        print(f"{col_name:<27} | NOT FOUND IN DATAFRAME")

# ---------------------------------------------------------
# 3. ADVANCED DISTRIBUTION PLOTS (Log-Hist + Boxplot)
# ---------------------------------------------------------
print("\n" + "=" * 60)
print("3. GENERATING PLOTS (Log-Scale Hist + Boxplot)")
print("=" * 60)

for col_name in all_kpis:
    if col_name in df.columns:
        series = pd.to_numeric(df[col_name], errors='coerce').dropna()

        if series.empty: continue

        # For Log-Scale Histogram, we need positive values only
        series_pos = series[series > 0]

        print(f"Generating plot for: {col_name}...")

        # Create Figure (Left: Log-Hist, Right: Boxplot)
        fig, ax = plt.subplots(1, 2, figsize=(16, 6))

        # --- LEFT PLOT: Log-Scale Histogram ---
        # Great for seeing the "Shape" of data that ranges from $100 to $100 Million
        if not series_pos.empty:
            sns.histplot(series_pos, bins=50, kde=True, log_scale=True, color="teal", ax=ax[0])
            ax[0].set_title(f"Log-Scale Distribution: {col_name}")
            ax[0].set_xlabel(f"{col_name} (Log Axis)")
            ax[0].grid(True, alpha=0.3, which="both")
        else:
            ax[0].text(0.5, 0.5, "No positive values for Log Plot", ha='center')

        # --- RIGHT PLOT: Box Plot (Standard) ---
        # Clearly shows the IQR and the Outliers (dots).
        sns.boxplot(x=series, color="orange", ax=ax[1])
        ax[1].set_title(f"Boxplot (Outliers): {col_name}")
        ax[1].set_xlabel("Value (Linear Scale)")
        ax[1].grid(True, alpha=0.3)

        # Add Red Line for Max Value (to emphasize the biggest giant)
        max_val = series.max()
        ax[1].axvline(max_val, color='red', linestyle='--', linewidth=1.5)
        ax[1].text(max_val, 0, f' Max', color='red', fontweight='bold', va='bottom', ha='right')

        # Final Layout
        plt.suptitle(f"Advanced Analysis: {col_name}", fontsize=16)
        plt.tight_layout()
        plt.show()

print("\n✅ Analysis Complete.")