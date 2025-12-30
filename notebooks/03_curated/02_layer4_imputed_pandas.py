import pandas as pd
import numpy as np
from pathlib import Path

# ---------------------------------------------------------
# 1. SETUP & LOAD CLEAN DATA
# ---------------------------------------------------------
CURRENT_FILE = Path(__file__).resolve()
PROJECT_ROOT = CURRENT_FILE.parents[3]
DATA_DIR = PROJECT_ROOT / "data"

# Input: The cleaned file (from the previous cleaning step)
input_path = DATA_DIR / "03_curated" / "gpr_ppr_curated_layer_4_clean.parquet"

print(f"Loading data from: {input_path}")
df_ready = pd.read_parquet(input_path)

# Create a working copy for imputation
df_imputed = df_ready.copy()

# ---------------------------------------------------------
# 2. DEEP DIVE: SUZHOU-LPT (Before Imputation)
# ---------------------------------------------------------
# We inspect Suzhou to confirm they have Headcount/External hours but missing BookedHours
print("\n--- Deep Dive: Suzhou-LPT (Before Imputation) ---")
suzhou_df = df_imputed[df_imputed["PlantName"] == "Suzhou-LPT"]
cols_to_view = ["PeriodDate", "BookedHours", "OutsourcedHours", "TemporaryWorkers", "FullTimeEquivalents"]

# Show first 5 rows
print(suzhou_df[cols_to_view].head(5))

# ---------------------------------------------------------
# 3. HYBRID WORKFORCE RECONSTRUCTION (The Imputation)
# ---------------------------------------------------------
print("\n--- Starting Hybrid Imputation Algorithm ---")

# A. Prepare Calculation Columns
# ------------------------------------
# 1. Total Heads = FTE + Temps
df_imputed["TotalStaff_Heads"] = (
    df_imputed["FullTimeEquivalents"].fillna(0) +
    df_imputed["TemporaryWorkers"].fillna(0)
)

# 2. Already Known Hours = Outsourced + Hired
df_imputed["External_Hours_Sum"] = (
    df_imputed["OutsourcedHours"].fillna(0) +
    df_imputed["HiredPersonnelHours"].fillna(0)
)

# B. Learn Productivity Factor (Hours per Head)
# ------------------------------------
# Filter for valid data (where we have both Hours AND Heads)
valid_data = df_imputed[
    (df_imputed["BookedHours"] > 0) &
    (df_imputed["TotalStaff_Heads"] > 0)
]

# Calculate Sums per Plant to get Weighted Average
grouped = valid_data.groupby("PlantName")[
    ["BookedHours", "External_Hours_Sum", "TotalStaff_Heads"]
].sum()

# Formula: (Total Booked - External) / Internal Heads
productivity_factors = (
    (grouped["BookedHours"] - grouped["External_Hours_Sum"]) /
    grouped["TotalStaff_Heads"]
)

# Map factor back to main dataframe
df_imputed["AvgHoursPerHead"] = df_imputed["PlantName"].map(productivity_factors)

# C. Apply Logic
# ------------------------------------
# Identify rows that need imputation (Null or 0 BookedHours)
condition_missing = (df_imputed["BookedHours"].isnull()) | (df_imputed["BookedHours"] == 0)

# Calculate Theoretical Hours: (Heads * Factor) + External
calculated_hours = (
    (df_imputed["TotalStaff_Heads"] * df_imputed["AvgHoursPerHead"]) +
    df_imputed["External_Hours_Sum"]
)

# Apply imputation
# We create a new column 'BookedHours_Imputed' initialized with original values
df_imputed["BookedHours_Imputed"] = df_imputed["BookedHours"]

# Fill gaps with calculated values (rounded to 2 decimals)
df_imputed.loc[condition_missing, "BookedHours_Imputed"] = calculated_hours.round(2)

# ---------------------------------------------------------
# 4. VERIFICATION & RESULTS
# ---------------------------------------------------------
print("✅ Imputation Applied.")

# Check 1: Did we fix the gaps?
# Filter for rows that were originally missing but had valid input data
check_filter = (
    (df_imputed["BookedHours"].isnull() | (df_imputed["BookedHours"] == 0)) &
    ((df_imputed["TotalStaff_Heads"] > 0) | (df_imputed["External_Hours_Sum"] > 0))
)

print(f"\n--- Verification: Rows Imputed ({check_filter.sum()} rows) ---")
print(df_imputed.loc[check_filter, ["PlantName", "BookedHours", "BookedHours_Imputed", "TotalStaff_Heads", "External_Hours_Sum"]].head(5))

# Check 2: Suzhou-LPT Result
print("\n--- Deep Dive: Suzhou-LPT (After Imputation) ---")
print(df_imputed[df_imputed["PlantName"] == "Suzhou-LPT"][["PeriodDate", "BookedHours", "BookedHours_Imputed"]].head(5))

# ---------------------------------------------------------
# 5. FINALIZE & SAVE
# ---------------------------------------------------------
# Define the output path
output_path = DATA_DIR / "03_curated" / "gpr_ppr_curated_layer_4_imputed.parquet"

# OPTIONAL: Clean up the dataframe before saving
# 1. Rename the imputed column to the standard name 'BookedHours' (if you want the final version to be seamless)
#    Or keep 'BookedHours_Imputed' if you want to distinguish it.
#    Here, I will update 'BookedHours' with the imputed values and drop the temp column.
df_imputed["BookedHours"] = df_imputed["BookedHours_Imputed"]

# 2. Drop the temporary calculation columns we created
cols_to_drop = [
    "BookedHours_Imputed",   # We just copied this into BookedHours
    "TotalStaff_Heads",      # Helper column
    "External_Hours_Sum",    # Helper column
    "AvgHoursPerHead"        # Helper column
]
df_final = df_imputed.drop(columns=cols_to_drop, errors="ignore")

# 3. Save to Parquet
print(f"Saving imputed data to: {output_path}")
df_final.to_parquet(output_path, index=False)

print("✅ Success! Imputed dataset saved.")