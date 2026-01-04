import pandas as pd
import numpy as np
from pathlib import Path

# ---------------------------------------------------------
# 1. SETUP & LOAD DATA
# ---------------------------------------------------------
CURRENT_FILE = Path(__file__).resolve()
# Assuming script is in a subdirectory, adjust parents if needed to find 'data' folder
PROJECT_ROOT = CURRENT_FILE.parents[3]
DATA_DIR = PROJECT_ROOT / "data"

# Input File (Curated Layer 4)
input_path = DATA_DIR / "03_curated" / "gpr_ppr_curated_layer_4.parquet"


# OUTPUT PATH (As requested)
output_path = DATA_DIR / "03_curated" / "gpr_ppr_curated_layer_4_clean.parquet"


print(f"Loading data from: {input_path}")
df_l4 = pd.read_parquet(input_path)

# Filter for ACTIVE plants only (as per your logic)
df_l4_active = df_l4[df_l4["PlantStatus"] == "active"].copy()

print(f"Data Loaded. Active Rows: {len(df_l4_active)}")

import pandas as pd

import pandas as pd

# 1. Setup Data (Start with your active dataframe)
# df_l4_active was loaded in previous steps
df_ready = df_l4_active.copy()

# ---------------------------------------------------------
# GROUP 1: USAGE / CONSUMPTION -> Apply ABS()
# ---------------------------------------------------------
# Logic: These have high negative percentages.
# The system books them as a deduction, but for analysis, we need the quantity.
cols_to_absolute = [
    "VacationHours",  # 80% negative
    "SickLeaveHours"  # 64% negative
]

for col in cols_to_absolute:
    if col in df_ready.columns:
        # Apply absolute value
        df_ready[col] = df_ready[col].abs()

# ---------------------------------------------------------
# GROUP 2: BALANCES / ACCOUNTS -> KEEP SIGN (Do nothing)
# ---------------------------------------------------------
# Logic: These have a mix of positive and negative values.
# Negative = Time off / Reduction. Positive = Extra work.
# We DO NOT touch these columns.
cols_to_keep_signed = [
    "OvertimeHours",  # 10% negative (Time off in lieu)
    "ShiftedHours",  # 15% negative (Shift swapping)
    "FlexibleHours",  # 8.5% negative (Flex account balance)
    "FlexibilityPercentage"  # 7.6% negative (Derived from Flex hours)
]

# (No code needed here, just listing them for your documentation)

# ---------------------------------------------------------
# GROUP 3: DATA ERRORS -> SET TO ZERO (0)
# ---------------------------------------------------------
# Logic: These have very low negative percentages (<1%).
# We interpret negative values as "No Activity" or "No Cost" and set them to 0.
cols_to_zero = [
    "BookedHours",  # 0.01%
    "NormalAttendance",  # 0.09%
    "OwnAttendance",  # 0.65%
    "HiredPersonnelHours",  # 0.03%
    "TemporaryWorkers",  # 0.03%
    "OutsourcedHours",  # 0.01%
    "Attendance",  # 0.14%
    "Efficiency",  # 0.09%
    "SickPercentage",  # 0.29%

    # Costs
    "CostCenterCost",  # 0.50%
    "PersonnelCost",  # 0.07%
    "DepreciationCost",  # 0.06%
    "EnergyCost",  # 0.68%
    "ContingentWorkforce",  # 0.55%
    "OutsourcedServices"  # 0.26%
]

for col in cols_to_zero:
    if col in df_ready.columns:
        # Convert to numeric first to ensure comparisons work (handles "null" strings)
        df_ready[col] = pd.to_numeric(df_ready[col], errors='coerce')

        # LOGIC CHANGE:
        # Find rows where value < 0 and set them to 0.0
        df_ready.loc[df_ready[col] < 0, col] = 0.0

# ---------------------------------------------------------
# VERIFICATION
# ---------------------------------------------------------
print("Zero-Imputation completed.")

# Check BookedHours: Should have 0 negatives, and no NULLs created by this step
# (Series < 0).sum() counts the True values
neg_count = (df_ready["BookedHours"] < 0).sum()
zero_count = (df_ready["BookedHours"] == 0).sum()

print(f"BookedHours negative count (Should be 0): {neg_count}")
print(f"BookedHours zero count (Should have increased): {zero_count}")



# ---------------------------------------------------------
# 5. SAVE FINAL FILE
# ---------------------------------------------------------
df_ready.to_parquet(output_path, index=False)
print(f"✅ Success! Cleaned file saved to: {output_path}")