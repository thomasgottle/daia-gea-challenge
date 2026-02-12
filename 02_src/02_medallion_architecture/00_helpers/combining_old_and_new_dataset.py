import pandas as pd
import numpy as np
from pathlib import Path

"""
Summary of code:
1. This file first loads the dataset given at the start of the project and the updated dataset for 2025 (provided on the 23th of January)
2. Then this file deletes the year 2025 of the initial dataset and includes the updated dataset for 2025
3. Finally a most recent dataset is exported
"""

# -------------------------------------------------
# 1. Access Data
# -------------------------------------------------

CURRENT_FILE = Path(__file__).resolve()
PROJECT_ROOT = CURRENT_FILE.parents[3]
DATA_DIR = PROJECT_ROOT / "01_data"

csv_path_legacy = DATA_DIR / "01_source_raw" / "gp_perfman_lab.raw.gpr_ppr_raw.csv"
csv_path_2025   = DATA_DIR / "01_source_raw" / "gp_perfman_lab.raw.gpr_ppr_raw_2025.csv"
csv_path_full   = DATA_DIR / "01_source_raw" / "gp_perfman_lab.raw.gpr_ppr_raw_full.csv"

# -------------------------------------------------
# 2. Load raw datasets
# -------------------------------------------------

df_legacy = pd.read_csv(csv_path_legacy)
df_2025   = pd.read_csv(csv_path_2025)

print(f"Legacy dataset shape: {df_legacy.shape}")
print(f"2025 dataset shape:   {df_2025.shape}")

# -------------------------------------------------
# 3. Remove 2025 data from legacy dataset
# -------------------------------------------------

df_legacy_no_2025 = df_legacy[df_legacy["YYYY"] != 2025].copy()

print(f"Legacy dataset (without 2025): {df_legacy_no_2025.shape}")

# -------------------------------------------------
# 4. Concatenate legacy + new 2025 data
# -------------------------------------------------

df_full = pd.concat(
    [df_legacy_no_2025, df_2025],
    axis=0,
    ignore_index=True
)

print(f"Full consolidated dataset: {df_full.shape}")

# -------------------------------------------------
# 5. Optional: sort for consistency
# -------------------------------------------------

if {"Plant", "YYYY", "Period"}.issubset(df_full.columns):
    df_full = df_full.sort_values(
        by=["Plant", "YYYY", "Period"]
    ).reset_index(drop=True)

# -------------------------------------------------
# 6. Save consolidated dataset
# -------------------------------------------------

df_full.to_csv(csv_path_full, index=False)

print(f"Consolidated dataset written to:\n{csv_path_full}")
