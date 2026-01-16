import pandas as pd
import numpy as np
from pathlib import Path

"""
Consumer imputation script (cleaned and documented)

Overview / purpose:
- Load the curated layer-4 parquet for consumer imputation.
- Impute missing values for `BookedHours`, `FullTimeEquivalents`, and `WorkingDays` using
  conservative, plant-aware rules.
- Provide clear verification outputs before saving.

Structure mirrors the original notebook/script for easy review:
 1. Access Data
 2. Deep dive sample (Suzhou)
 3. Hybrid imputation (BookedHours) with safety checks
 4. Additional median imputations (FTE, WorkingDays) + clipping
 5. Verification & results
 6. Finalize & save

Notes:
- This file keeps the explanatory style and order of the original, but adds guards
  to avoid introducing extreme outliers and to prefer plant-level statistics only when
  there are enough valid observations.
"""

# ---------------------------------------------------------
# 1. Access Data
# ---------------------------------------------------------
CURRENT_FILE = Path(__file__).resolve()
PROJECT_ROOT = CURRENT_FILE.parents[3]
DATA_DIR = PROJECT_ROOT / "data"

# Prefer the cleaned input but fallback to available parquet if clean isn't present
input_clean = DATA_DIR / "03_curated" / "gpr_ppr_curated_layer_4_clean.parquet"
input_fallback = DATA_DIR / "03_curated" / "gpr_ppr_curated_layer_4.parquet"

if input_clean.exists():
    input_path = input_clean
    print(f"Loading (clean): {input_path}")
elif input_fallback.exists():
    input_path = input_fallback
    print(f"Clean not found — loading fallback: {input_path}")
else:
    raise FileNotFoundError(f"Neither {input_clean} nor {input_fallback} exist")

df_ready = pd.read_parquet(input_path)

# Working copy for imputation (keep original df_ready)
df_imputed = df_ready.copy()

# ---------------------------------------------------------
# 2. DEEP DIVE: SUZHOU-LPT (Before Imputation)
# ---------------------------------------------------------
print("\n--- Deep Dive: Suzhou-LPT (Before Imputation) ---")
suzhou_df = df_imputed[df_imputed["PlantName"] == "Suzhou-LPT"]
cols_to_view = ["PeriodDate", "BookedHours", "OutsourcedHours", "TemporaryWorkers", "FullTimeEquivalents"]
print(suzhou_df[cols_to_view].head(5))

# ---------------------------------------------------------
# 3. HYBRID WORKFORCE RECONSTRUCTION (The Imputation)
# ---------------------------------------------------------
print("\n--- Starting Hybrid Imputation Algorithm ---")

# A. Prepare helper columns
df_imputed["TotalStaff_Heads"] = (
    df_imputed.get("FullTimeEquivalents", 0).fillna(0) +
    df_imputed.get("TemporaryWorkers", 0).fillna(0)
)

df_imputed["External_Hours_Sum"] = (
    df_imputed.get("OutsourcedHours", 0).fillna(0) +
    df_imputed.get("HiredPersonnelHours", 0).fillna(0)
)

# B. Learn plant productivity (hours per internal head) from valid rows
valid_data = df_imputed[(df_imputed["BookedHours"] > 0) & (df_imputed["TotalStaff_Heads"] > 0)]
grouped = valid_data.groupby("PlantName")[['BookedHours','External_Hours_Sum','TotalStaff_Heads']].sum()
productivity_factors = ((grouped['BookedHours'] - grouped['External_Hours_Sum']) / grouped['TotalStaff_Heads']).replace([np.inf, -np.inf], np.nan)
df_imputed['AvgHoursPerHead'] = df_imputed['PlantName'].map(productivity_factors)

# C. Apply imputation logic with safety rules
# - Only impute when Plant has at least N_MIN_VALID valid rows to learn from
# - Only impute rows with TotalStaff_Heads > 0 and a non-null AvgHoursPerHead
N_MIN_VALID = 5
valid_counts = valid_data.groupby('PlantName').size()
allowed_plants = set(valid_counts[valid_counts >= N_MIN_VALID].index)

condition_missing = df_imputed['BookedHours'].isnull() | (df_imputed['BookedHours'] == 0)
calc_hours = (df_imputed['TotalStaff_Heads'] * df_imputed['AvgHoursPerHead']) + df_imputed['External_Hours_Sum']

# Start from a column that preserves original values
df_imputed['BookedHours_Imputed'] = df_imputed['BookedHours']

# Build mask of rows we will impute
can_impute = condition_missing & df_imputed['AvgHoursPerHead'].notna() & (df_imputed['TotalStaff_Heads'] > 0) & df_imputed['PlantName'].isin(allowed_plants)
df_imputed.loc[can_impute, 'BookedHours_Imputed'] = calc_hours.loc[can_impute].round(2)

# After initial imputation, apply a plant-level cap to avoid extreme values
if not valid_data.empty:
    plant_caps = valid_data.groupby('PlantName')['BookedHours'].quantile(0.95)
    global_cap = valid_data['BookedHours'].quantile(0.99)
else:
    plant_caps = pd.Series(dtype=float)
    global_cap = np.nan

def _cap_booked(row):
    val = row['BookedHours_Imputed']
    plant = row['PlantName']
    cap = plant_caps.get(plant, np.nan) if hasattr(plant_caps, 'get') else (plant_caps.loc[plant] if plant in plant_caps.index else np.nan)
    if pd.isna(cap):
        cap = global_cap
    if pd.isna(cap):
        return val
    return min(val, cap)

before_vals = df_imputed.loc[can_impute, 'BookedHours_Imputed'].copy()
df_imputed.loc[can_impute, 'BookedHours_Imputed'] = df_imputed.loc[can_impute].apply(_cap_booked, axis=1)
clipped_count = (before_vals > df_imputed.loc[can_impute, 'BookedHours_Imputed']).sum() if len(before_vals) else 0

print(f"Plants used for learning productivity: {len(allowed_plants)} (min valid rows={N_MIN_VALID})")
print(f"BookedHours imputed (initial mask): {can_impute.sum()} rows, clipped: {int(clipped_count)}")

# ---------------------------------------------------------
# 4. OPTIONAL: Impute FTE and WorkingDays (hierarchical median)
# ---------------------------------------------------------
print("\n--- Imputing FullTimeEquivalents and WorkingDays (median hierarchy) ---")
if 'Year' not in df_imputed.columns and 'PeriodDate' in df_imputed.columns:
    df_imputed['Year'] = pd.to_datetime(df_imputed['PeriodDate']).dt.year

if 'FullTimeEquivalents' in df_imputed.columns:
    df_imputed['FullTimeEquivalents'] = df_imputed['FullTimeEquivalents'].fillna(
        df_imputed.groupby(['PlantName','Year'])['FullTimeEquivalents'].transform('median')
    )
    df_imputed['FullTimeEquivalents'] = df_imputed['FullTimeEquivalents'].fillna(
        df_imputed.groupby('PlantName')['FullTimeEquivalents'].transform('median')
    )
    df_imputed['FullTimeEquivalents'] = df_imputed['FullTimeEquivalents'].fillna(df_imputed['FullTimeEquivalents'].median())

if 'WorkingDays' in df_imputed.columns:
    df_imputed['WorkingDays'] = df_imputed['WorkingDays'].fillna(
        df_imputed.groupby(['PlantName','Year'])['WorkingDays'].transform('median')
    )
    df_imputed['WorkingDays'] = df_imputed['WorkingDays'].fillna(
        df_imputed.groupby('PlantName')['WorkingDays'].transform('median')
    )
    df_imputed['WorkingDays'] = df_imputed['WorkingDays'].fillna(df_imputed['WorkingDays'].median())
    # Clip obvious out-of-range values
    oob_before = (~df_imputed['WorkingDays'].between(1,31)).sum()
    df_imputed['WorkingDays'] = df_imputed['WorkingDays'].clip(lower=1, upper=31)
    oob_after = (~df_imputed['WorkingDays'].between(1,31)).sum()
    print(f'WorkingDays out-of-range before: {oob_before}, after clip: {oob_after}')

# ---------------------------------------------------------
# 5. VERIFICATION & RESULTS
# ---------------------------------------------------------
print('\n--- Verification: Summary statistics and imputed-value checks ---')

# Compact before/after summary for key vars
vars_of_interest = ['BookedHours','FullTimeEquivalents','WorkingDays']
for v in vars_of_interest:
    if v in df_ready.columns or v in df_imputed.columns:
        before = df_ready[v] if v in df_ready.columns else pd.Series(dtype=float)
        after = df_imputed[v] if v in df_imputed.columns else pd.Series(dtype=float)
        print(f"\n--- {v} ---")
        if not before.empty:
            print('Before:')
            print(before.describe())
        if not after.empty:
            print('After:')
            print(after.describe())

# Imputed counts
imputed_counts = {}
if 'BookedHours' in df_ready.columns and 'BookedHours' in df_imputed.columns:
    imputed_counts['BookedHours'] = int(((df_ready['BookedHours'].isna()) & (df_imputed['BookedHours_Imputed'].notna())).sum())
if 'FullTimeEquivalents' in df_ready.columns and 'FullTimeEquivalents' in df_imputed.columns:
    imputed_counts['FullTimeEquivalents'] = int(((df_ready['FullTimeEquivalents'].isna()) & (df_imputed['FullTimeEquivalents'].notna())).sum())
if 'WorkingDays' in df_ready.columns and 'WorkingDays' in df_imputed.columns:
    imputed_counts['WorkingDays'] = int(((df_ready['WorkingDays'].isna()) & (df_imputed['WorkingDays'].notna())).sum())

print('\nImputed counts (originally missing -> present):')
print(imputed_counts)

# Show sample of imputed & clipped BookedHours rows for manual inspection
imputed_mask = (df_ready.get('BookedHours').isna()) & (df_imputed['BookedHours_Imputed'].notna())
clipped_mask = imputed_mask & (df_imputed['BookedHours_Imputed'] < df_imputed.get('BookedHours', df_imputed['BookedHours_Imputed']))
if imputed_mask.any():
    print('\nSample imputed rows (BookedHours):')
    print(df_imputed.loc[imputed_mask, ['PlantName','PeriodDate','TotalStaff_Heads','External_Hours_Sum','BookedHours_Imputed']].head(10))
if clipped_mask.any():
    print('\nSample clipped imputed rows (BookedHours capped):')
    print(df_imputed.loc[clipped_mask, ['PlantName','PeriodDate','BookedHours_Imputed']].head(10))

# ---------------------------------------------------------
# 6. FINALIZE & SAVE
# ---------------------------------------------------------
# Apply imputations into the main `BookedHours` column and clean helper cols
df_imputed['BookedHours'] = df_imputed['BookedHours_Imputed']
cols_to_drop = ['BookedHours_Imputed','TotalStaff_Heads','External_Hours_Sum','AvgHoursPerHead']
df_final = df_imputed.drop(columns=cols_to_drop, errors='ignore')

output_path = DATA_DIR / "03_curated" / "gpr_ppr_curated_layer_4_imputed.parquet"
print(f"Saving imputed data to: {output_path}")
df_final.to_parquet(output_path, index=False)
print("Success! Imputed dataset saved.")