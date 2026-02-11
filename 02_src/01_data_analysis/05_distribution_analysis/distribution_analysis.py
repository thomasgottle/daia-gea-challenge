import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path

"""
Summary of notebook:
1. Loads Curated Data: Reads the cleaned Layer 4 dataset
2. Statistical Summary: Generates a detailed text table showing mean, standard deviation,
   min, max, and quartiles for selected KPIs
3. Visual Distribution Analysis: Log-scale histogram and boxplot for each KPI
"""

# ---------------------------------------------------------
# 1. SETUP & LOAD
# ---------------------------------------------------------
CURRENT_FILE = Path(__file__).resolve()
PROJECT_ROOT = CURRENT_FILE.parents[3]
DATA_DIR = PROJECT_ROOT / "01_data"

input_path = DATA_DIR / "03_curated" / "gpr_ppr_curated_layer_4.parquet"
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
# 2. STATISTICAL SUMMARY TABLE
# ---------------------------------------------------------
print("\n" + "=" * 130)
print("2. STATISTICAL SUMMARY TABLE")
print("=" * 130)

# Print header
print(
    f"{'KPI Name':<27} | {'Mean (Ø)':<12} | {'StdDev':<12} | {'Min':<12} | "
    f"{'25% (Q1)':<10} | {'50% (Med)':<10} | {'75% (Q3)':<10} | {'Max':<12}"
)
print("-" * 130)

# Loop through KPIs
for col_name in all_kpis:
    if col_name in df.columns:
        series = pd.to_numeric(df[col_name], errors="coerce").dropna()

        if series.empty:
            print(f"{col_name:<27} | EMPTY / ALL NAN")
            continue

        val_mean = series.mean()
        val_std = series.std()
        val_min = series.min()
        val_max = series.max()
        val_25 = series.quantile(0.25)
        val_50 = series.quantile(0.50)
        val_75 = series.quantile(0.75)

        def fmt(x):
            return f"{x:,.2f}" if pd.notna(x) else "NaN"

        print(
            f"{col_name:<27} | {fmt(val_mean):<12} | {fmt(val_std):<12} | "
            f"{fmt(val_min):<12} | {fmt(val_25):<10} | {fmt(val_50):<10} | "
            f"{fmt(val_75):<10} | {fmt(val_max):<12}"
        )
    else:
        print(f"{col_name:<27} | NOT FOUND IN DATAFRAME")

# ---------------------------------------------------------
# 3. ADVANCED DISTRIBUTION PLOTS
# ---------------------------------------------------------
print("\n" + "=" * 60)
print("3. GENERATING PLOTS (Log-Scale Histogram & Boxplot)")
print("=" * 60)

for col_name in all_kpis:
    if col_name not in df.columns:
        continue

    series = pd.to_numeric(df[col_name], errors="coerce").dropna()
    if series.empty:
        continue

    # Only positive values for log-scale histogram
    series_pos = series[series > 0]

    print(f"Generating plot for: {col_name}...")

    fig, ax = plt.subplots(1, 2, figsize=(16, 6))

    # --- LEFT: Log-scale histogram ---
    if not series_pos.empty:
        ax[0].hist(
            series_pos,
            bins=50,
            color="teal",
            edgecolor="black"
        )
        ax[0].set_xscale("log")
        ax[0].set_title(f"Log-Scale Distribution: {col_name}")
        ax[0].set_xlabel(f"{col_name} (Log Scale)")
        ax[0].grid(True, which="both", alpha=0.3)
    else:
        ax[0].text(
            0.5, 0.5,
            "No positive values for log-scale plot",
            ha="center",
            va="center"
        )

    # --- RIGHT: Boxplot ---
    ax[1].boxplot(
        series,
        vert=False,
        patch_artist=True,
        boxprops=dict(facecolor="orange", color="black"),
        medianprops=dict(color="black"),
        whiskerprops=dict(color="black"),
        capprops=dict(color="black"),
        flierprops=dict(
            marker="o",
            markerfacecolor="gray",
            markersize=4,
            alpha=0.6
        )
    )

    ax[1].set_title(f"Boxplot (Outliers): {col_name}")
    ax[1].set_xlabel("Value (Linear Scale)")
    ax[1].grid(True, alpha=0.3)

    # Highlight maximum value
    max_val = series.max()
    ax[1].axvline(max_val, color="red", linestyle="--", linewidth=1.5)
    ax[1].text(
        max_val, 0,
        " Max",
        color="red",
        fontweight="bold",
        va="bottom",
        ha="right"
    )

    plt.suptitle(f"Advanced Distribution Analysis: {col_name}", fontsize=16)
    plt.tight_layout()
    plt.show()

print("\nAnalysis complete.")
