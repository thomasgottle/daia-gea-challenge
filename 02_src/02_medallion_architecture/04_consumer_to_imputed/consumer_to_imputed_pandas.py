import pandas as pd
import numpy as np
from pathlib import Path

"""
Consumer imputation script

Overview / purpose:
- Load the consumer layer-4 parquet for consumer imputation.
- Impute missing values for `BookedHours`, `FullTimeEquivalents`, and `WorkingDays` using
  conservative, plant-aware rules.
- Provide clear verification outputs before saving.

Structure mirrors the original notebook/script for easy review:
 1. Access Data (loaded from "01_data/04_consumer")
 2. Deep dive sample (Suzhou)
 3. Hybrid imputation (BookedHours) with safety checks
 4. Additional median imputations (FTE, WorkingDays) + clipping
 5. Verification & results
 6. Calculation of missing KPIs (CostPerBookedHour & HoursPerUnit)
 7. Finalize & save imputed dataset for layer 4
 8. Aggregate layer 2, recalculate KPIs and safe imputed dataset for layer 2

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
DATA_DIR = PROJECT_ROOT / "01_data"

# Input: The cleaned file (from the previous cleaning step)
input_path = DATA_DIR / "04_consumer" / "gpr_ppr_curated_layer_4_consumer.parquet"

print(f"Loading data from: {input_path}")
df_ready = pd.read_parquet(input_path)

# Working copy for imputation (keep original df_ready)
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
    df_imputed.get("FullTimeEquivalents", 0).fillna(0) +
    df_imputed.get("TemporaryWorkers", 0).fillna(0)
)

# 2. Already Known Hours = Outsourced + Hired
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
calculated_hours = (df_imputed['TotalStaff_Heads'] * df_imputed['AvgHoursPerHead']) + df_imputed['External_Hours_Sum']

# Start from a column that preserves original values
df_imputed['BookedHours_Imputed'] = df_imputed['BookedHours']

# Build mask of rows we will impute
can_impute = condition_missing & df_imputed['AvgHoursPerHead'].notna() & (df_imputed['TotalStaff_Heads'] > 0) & df_imputed['PlantName'].isin(allowed_plants)
df_imputed.loc[can_impute, 'BookedHours_Imputed'] = calculated_hours.loc[can_impute].round(2)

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
# 3.5 FILL REMAINING BOOKEDHOURS GAPS WITH LOGICAL ZERO
# ---------------------------------------------------------
print("\n--- Addressing remaining BookedHours gaps (Logical Zero) ---")

# Identify rows that are still missing BookedHours after imputation
remaining_bh_missing = df_imputed['BookedHours_Imputed'].isna() | (df_imputed['BookedHours_Imputed'] == 0)

# Check if these rows effectively have 0 headcount
zero_headcount_bh_mask = (
    remaining_bh_missing & 
    (df_imputed.get('TotalStaff_Heads', 0) == 0)
)

count_logical_zeros_bh = int(zero_headcount_bh_mask.sum())

if count_logical_zeros_bh > 0:
    # Fill with 0.0
    df_imputed.loc[zero_headcount_bh_mask, 'BookedHours_Imputed'] = 0.0
    
    print(f"Filled {count_logical_zeros_bh} BookedHours rows with 0.0 because TotalStaff_Heads was 0.")
else:
    print("No zero-headcount gaps found for BookedHours.")

# Final check
remaining_bh = int((df_imputed['BookedHours_Imputed'].isna() | (df_imputed['BookedHours_Imputed'] == 0)).sum())
print(f"Final BookedHours missing/zero count: {remaining_bh}")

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
# 4.5 CostOfWorkforce (Temp-worker focused median-based hierarchy)
# ---------------------------------------------------------
print("\n--- CostOfWorkforce: Cost per Temporary Worker (Plant+Year → Plant → Global median) ---")
col = 'CostOfWorkforce'
if col not in df_imputed.columns:
    print(f"Column {col} not present — skipping CostOfWorkforce imputation.")
else:
    # Preserve original
    df_imputed[col + '_original'] = df_imputed[col]

    total_missing_pct = df_imputed[col].isna().mean() * 100
    print(f"Total {col} missing: {total_missing_pct:.2f}%")

    # Ensure Year exists
    if 'Year' not in df_imputed.columns and 'PeriodDate' in df_imputed.columns:
        df_imputed['Year'] = pd.to_datetime(df_imputed['PeriodDate']).dt.year

    N_MIN_VALID = 5

    # =======================
    # PRIMARY: Cost per Temporary Worker (correlation ~0.96)
    # =======================
    valid_temp = df_imputed[
        df_imputed[col].notna() & 
        df_imputed.get('TemporaryWorkers', pd.Series(0, index=df_imputed.index)).gt(0)
    ].copy()

    if not valid_temp.empty and 'TemporaryWorkers' in df_imputed.columns:
        # Calculate per-row cost per temp (outlier-resistant)
        valid_temp['cost_per_temp'] = valid_temp[col] / valid_temp['TemporaryWorkers']
        
        # Learn median rates at each hierarchy level
        rate_temp_py = valid_temp.groupby(['PlantName', 'Year'])['cost_per_temp'].median()
        rate_temp_p = valid_temp.groupby('PlantName')['cost_per_temp'].median()
        rate_temp_global = valid_temp['cost_per_temp'].median()
        
        # Count observations per plant for N_MIN_VALID guard
        temp_counts_py = valid_temp.groupby(['PlantName', 'Year']).size()
        temp_counts_p = valid_temp.groupby('PlantName').size()
        allowed_temp_plants = set(temp_counts_p[temp_counts_p >= N_MIN_VALID].index)
        
        print(f"Learned temp rates from {len(valid_temp)} valid observations")
        print(f"  Plant+Year combinations: {len(rate_temp_py)}")
        print(f"  Plants (≥{N_MIN_VALID} obs): {len(allowed_temp_plants)}")
        print(f"  Global median: {rate_temp_global:.2f}")
    else:
        rate_temp_py = pd.Series(dtype=float)
        rate_temp_p = pd.Series(dtype=float)
        rate_temp_global = np.nan
        allowed_temp_plants = set()
        print("No valid Temporary Worker data for rate learning")

    # =======================
    # FALLBACK: Cost per Total Staff Head (rare, when TemporaryWorkers missing)
    # =======================
    valid_head = df_imputed[
        df_imputed[col].notna() & 
        df_imputed.get('TotalStaff_Heads', pd.Series(0, index=df_imputed.index)).gt(0)
    ].copy()

    if not valid_head.empty and 'TotalStaff_Heads' in df_imputed.columns:
        valid_head['cost_per_head'] = valid_head[col] / valid_head['TotalStaff_Heads']
        
        rate_head_py = valid_head.groupby(['PlantName', 'Year'])['cost_per_head'].median()
        rate_head_p = valid_head.groupby('PlantName')['cost_per_head'].median()
        rate_head_global = valid_head['cost_per_head'].median()
        
        head_counts_p = valid_head.groupby('PlantName').size()
        allowed_head_plants = set(head_counts_p[head_counts_p >= N_MIN_VALID].index)
        
        print(f"Fallback head rates from {len(valid_head)} observations (global median: {rate_head_global:.2f})")
    else:
        rate_head_py = pd.Series(dtype=float)
        rate_head_p = pd.Series(dtype=float)
        rate_head_global = np.nan
        allowed_head_plants = set()

    # =======================
    # IMPUTATION APPLICATION
    # =======================
    df_imputed['CostOfWorkforce_imputed'] = False
    df_imputed['CostOfWorkforce_imputation_method'] = None

    missing_mask = df_imputed[col].isna()
    has_temp_mask = df_imputed.get('TemporaryWorkers', pd.Series(0, index=df_imputed.index)).gt(0)
    has_heads_mask = df_imputed.get('TotalStaff_Heads', pd.Series(0, index=df_imputed.index)).gt(0)

    # Map rates to all rows
    df_imputed['py_key'] = list(zip(df_imputed['PlantName'], df_imputed.get('Year', pd.Series(np.nan, index=df_imputed.index))))
    df_imputed['rate_temp_py'] = df_imputed['py_key'].map(rate_temp_py.to_dict() if not rate_temp_py.empty else {})
    df_imputed['rate_temp_p'] = df_imputed['PlantName'].map(rate_temp_p.to_dict() if not rate_temp_p.empty else {})
    df_imputed['rate_head_py'] = df_imputed['py_key'].map(rate_head_py.to_dict() if not rate_head_py.empty else {})
    df_imputed['rate_head_p'] = df_imputed['PlantName'].map(rate_head_p.to_dict() if not rate_head_p.empty else {})

    # PRIMARY PATH: Temporary Worker rates (Plant+Year → Plant → Global)
    use_temp_py = missing_mask & has_temp_mask & df_imputed['rate_temp_py'].notna()
    df_imputed.loc[use_temp_py, col] = (df_imputed.loc[use_temp_py, 'rate_temp_py'] * df_imputed.loc[use_temp_py, 'TemporaryWorkers']).round(2)
    df_imputed.loc[use_temp_py, 'CostOfWorkforce_imputed'] = True
    df_imputed.loc[use_temp_py, 'CostOfWorkforce_imputation_method'] = 'cost_per_temp_plant_year'

    use_temp_p = missing_mask & has_temp_mask & df_imputed['rate_temp_p'].notna() & df_imputed['PlantName'].isin(allowed_temp_plants)
    use_temp_p = use_temp_p & ~use_temp_py
    df_imputed.loc[use_temp_p, col] = (df_imputed.loc[use_temp_p, 'rate_temp_p'] * df_imputed.loc[use_temp_p, 'TemporaryWorkers']).round(2)
    df_imputed.loc[use_temp_p, 'CostOfWorkforce_imputed'] = True
    df_imputed.loc[use_temp_p, 'CostOfWorkforce_imputation_method'] = 'cost_per_temp_plant'

    use_temp_global = missing_mask & has_temp_mask & pd.notna(rate_temp_global)
    use_temp_global = use_temp_global & ~use_temp_py & ~use_temp_p
    df_imputed.loc[use_temp_global, col] = (rate_temp_global * df_imputed.loc[use_temp_global, 'TemporaryWorkers']).round(2)
    df_imputed.loc[use_temp_global, 'CostOfWorkforce_imputed'] = True
    df_imputed.loc[use_temp_global, 'CostOfWorkforce_imputation_method'] = 'cost_per_temp_global'

    # FALLBACK PATH: Total Staff Head rates (only when TemporaryWorkers unavailable)
    still_missing = df_imputed[col].isna()
    use_head_py = still_missing & has_heads_mask & df_imputed['rate_head_py'].notna()
    df_imputed.loc[use_head_py, col] = (df_imputed.loc[use_head_py, 'rate_head_py'] * df_imputed.loc[use_head_py, 'TotalStaff_Heads']).round(2)
    df_imputed.loc[use_head_py, 'CostOfWorkforce_imputed'] = True
    df_imputed.loc[use_head_py, 'CostOfWorkforce_imputation_method'] = 'cost_per_head_plant_year'

    use_head_p = still_missing & has_heads_mask & df_imputed['rate_head_p'].notna() & df_imputed['PlantName'].isin(allowed_head_plants)
    use_head_p = use_head_p & ~use_head_py
    df_imputed.loc[use_head_p, col] = (df_imputed.loc[use_head_p, 'rate_head_p'] * df_imputed.loc[use_head_p, 'TotalStaff_Heads']).round(2)
    df_imputed.loc[use_head_p, 'CostOfWorkforce_imputed'] = True
    df_imputed.loc[use_head_p, 'CostOfWorkforce_imputation_method'] = 'cost_per_head_plant'

    use_head_global = still_missing & has_heads_mask & pd.notna(rate_head_global)
    use_head_global = use_head_global & ~use_head_py & ~use_head_p
    df_imputed.loc[use_head_global, col] = (rate_head_global * df_imputed.loc[use_head_global, 'TotalStaff_Heads']).round(2)
    df_imputed.loc[use_head_global, 'CostOfWorkforce_imputed'] = True
    df_imputed.loc[use_head_global, 'CostOfWorkforce_imputation_method'] = 'cost_per_head_global'

    # =======================
    # OUTLIER CAPS (Plant 95% / Global 99%)
    # =======================
    valid_observed = df_imputed[df_imputed[col + '_original'].notna()]
    if not valid_observed.empty:
        plant_caps = valid_observed.groupby('PlantName')[col + '_original'].quantile(0.95)
        global_cap = valid_observed[col + '_original'].quantile(0.99)
    else:
        plant_caps = pd.Series(dtype=float)
        global_cap = np.nan

    caps_mapped = df_imputed['PlantName'].map(plant_caps).fillna(global_cap)

    imputed_mask = df_imputed[col + '_original'].isna() & df_imputed[col].notna()
    before_vals = df_imputed.loc[imputed_mask, col].copy()
    if imputed_mask.any():
        df_imputed.loc[imputed_mask, col] = df_imputed.loc[imputed_mask, col].clip(upper=caps_mapped[imputed_mask])
        clipped_count = int((before_vals > df_imputed.loc[imputed_mask, col]).sum())
    else:
        clipped_count = 0

    # =======================
    # SUMMARY
    # =======================
    total_imputed = int(df_imputed['CostOfWorkforce_imputed'].sum())
    print(f"\nTotal imputed: {total_imputed} rows ({total_imputed/len(df_imputed)*100:.2f}%)")
    print(f"Clipped (plant 95%/global 99% cap): {clipped_count} rows")

    if total_imputed > 0:
        method_counts = df_imputed.loc[df_imputed['CostOfWorkforce_imputed'], 'CostOfWorkforce_imputation_method'].value_counts()
        print("\nImputation methods used:")
        print(method_counts.to_frame(name='count'))

        print('\nSample imputed rows:')
        print(df_imputed.loc[df_imputed['CostOfWorkforce_imputed'], ['PlantName', 'PeriodDate', 'TemporaryWorkers', 'TotalStaff_Heads', col, 'CostOfWorkforce_imputation_method']].head(20))

    # Cleanup
    df_imputed.drop(columns=[c for c in ['py_key', 'rate_temp_py', 'rate_temp_p', 'rate_head_py', 'rate_head_p'] if c in df_imputed.columns], inplace=True)

# ---------------------------------------------------------
# 4.6 FILL REMAINING GAPS WITH LOGICAL ZERO
# ---------------------------------------------------------
print("\n--- Addressing remaining CostOfWorkforce gaps (Logical Zero) ---")

# Identify rows that are still missing CostOfWorkforce
remaining_missing = df_imputed['CostOfWorkforce'].isna()

# Check if these rows effectively have 0 headcount
# (We assume NAs in TemporaryWorkers imply 0 if TotalStaff_Heads is also 0/low)
zero_headcount_mask = (
    remaining_missing & 
    (df_imputed.get('TotalStaff_Heads', 0) == 0)
)

count_logical_zeros = int(zero_headcount_mask.sum())

if count_logical_zeros > 0:
    # Fill with 0.0
    df_imputed.loc[zero_headcount_mask, 'CostOfWorkforce'] = 0.0
    
    # Update flags to reflect this wasn't a "median" guess, but a logical fill
    df_imputed.loc[zero_headcount_mask, 'CostOfWorkforce_imputed'] = True
    df_imputed.loc[zero_headcount_mask, 'CostOfWorkforce_imputation_method'] = 'logical_zero_no_headcount'
    
    print(f"Filled {count_logical_zeros} rows with 0.0 because TotalStaff_Heads was 0.")
    
    # Show sample
    print("\nSample logical zero rows:")
    print(df_imputed.loc[zero_headcount_mask, ['PlantName', 'PeriodDate', 'TotalStaff_Heads', 'TemporaryWorkers', 'FullTimeEquivalents', 'CostOfWorkforce', 'CostOfWorkforce_imputation_method']].head(10))
else:
    print("No zero-headcount gaps found.")

# Final check
remaining = int(df_imputed['CostOfWorkforce'].isna().sum())
print(f"\nFinal CostOfWorkforce missing count: {remaining} (Should be near 0)")

if remaining > 0:
    print(f"⚠ Warning: {remaining} rows still missing after logical zero fill.")
    print("These may have TotalStaff_Heads > 0 but lack both TemporaryWorkers and cost predictors.")
    print("Consider manual review or leave as NA for analysis.")

# ---------------------------------------------------------
# 5. VERIFICATION & RESULTS
# ---------------------------------------------------------
print('\n--- Verification: Summary statistics and imputed-value checks ---')

# Compact before/after summary for key vars
vars_of_interest = ['BookedHours','FullTimeEquivalents','WorkingDays','CostOfWorkforce']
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

# Include CostOfWorkforce in imputed counts if present
if 'CostOfWorkforce' in df_ready.columns and 'CostOfWorkforce' in df_imputed.columns:
    imputed_counts['CostOfWorkforce'] = int(((df_ready['CostOfWorkforce'].isna()) & (df_imputed['CostOfWorkforce'].notna())).sum())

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
# 6. Calculate the missing KPIs (Cost/booked hour, Hours per unit)
# ---------------------------------------------------------

# --- 6.1) Cost per Booked Hour
# Formula: CostCenterCost * 1000 / BookedHours

df_imputed["CostPerBookedHour"] = np.where(
    df_imputed["BookedHours"] > 0,
    df_imputed["CostCenterCost"] * 1000 / df_imputed["BookedHours"],
    0.0
)

# --- 6.2) Hours per Unit
# Formula: (BookedHours + OutsourcedHours) / UnitsProduced

df_imputed["HoursPerUnit"] = np.where(
    df_imputed["UnitsProduced"] > 0,
    (
        np.where(df_imputed["BookedHours"] > 0, df_imputed["BookedHours"], 0.0)
        + df_imputed["OutsourcedHours"]
    ) / df_imputed["UnitsProduced"],
    0.0
)

# ---------------------------------------------------------
# 7. FINALIZE & SAVE (Layer 4)
# ---------------------------------------------------------
print("\n--- Finalizing and saving imputed dataset ---")

# Apply BookedHours imputations into the main column
df_imputed['BookedHours'] = df_imputed['BookedHours_Imputed']

# Drop helper columns used during imputation
# Also drop CostOfWorkforce provenance columns as they are no longer needed
cols_to_drop = [
    'BookedHours_Imputed',
    'TotalStaff_Heads',
    'External_Hours_Sum',
    'AvgHoursPerHead',
    'CostOfWorkforce_original',
    'CostOfWorkforce_imputed',
    'CostOfWorkforce_imputation_method'
]
df_final = df_imputed.drop(columns=cols_to_drop, errors='ignore')

# Summary before save
print(f"Final dataset shape: {df_final.shape}")
print(f"Columns preserved: {len(df_final.columns)}")
print("Helper and provenance columns dropped for clean final output.")

# Save to parquet
output_path = DATA_DIR / "05_imputed" / "gpr_ppr_layer_4_imputed.parquet"
print(f"\nSaving imputed data to: {output_path}")
df_final.to_parquet(output_path, index=False)
print("Success! Imputed dataset saved.")
print(f"Output contains {len(df_final)} rows across {len(df_final.columns)} columns.")

# ---------------------------------------------------------
# 8. AGGREGATION FROM LAYER 4 TO LAYER 2 
# ---------------------------------------------------------
print("\n--- Aggregating Layer 4 data to Layer 2 (Plant-level) ---")

# ---------------------------------------------------------
# 8.1 Filter dataset for ACTUAL values only
# ---------------------------------------------------------
if "VersionType" in df_final.columns:
    df_layer4 = df_final[df_final["VersionType"] == "Actual"].copy()
    print(f"Filtered to ACTUAL only: {len(df_layer4)} rows remaining")
else:
    df_layer4 = df_final.copy()
    print("Column 'VersionType' not found – proceeding without filtering")

df_layer4["PeriodDate"] = pd.to_datetime(df_layer4["PeriodDate"])

# ---------------------------------------------------------
# 8.2 Aggregation logic (Layer 4 → Layer 2)
# ---------------------------------------------------------

agg_dict = {
    # Workforce & attendance
    "BookedHours": "sum",
    "FullTimeEquivalents": "max",
    "TheoreticalAttendance": "sum",
    "NormalAttendance": "sum",
    "OwnAttendance": "sum",
    "SickLeaveHours": "sum",
    "VacationHours": "sum",
    "OvertimeHours": "sum",
    "ShiftToFromOtherDepartment": "sum",
    "HiredPersonnelHours": "sum",
    "TemporaryWorkers": "sum",
    "WorkingDays": "mean",

    # Cost & production
    "OutsourcedHours": "sum",
    "CostCenterCost": "sum",
    "PersonnelCost": "sum",
    "DepreciationCost": "sum",
    "EnergyCost": "sum",
    "CostOfWorkforce": "sum",
    "CostOfWorkforceFactorized": "sum",
    "OutsourcedServicesDirectCost": "sum",
    "UnitsProduced": "sum"
}

# Keep only columns that actually exist
agg_dict = {k: v for k, v in agg_dict.items() if k in df_layer4.columns}

df_layer2 = (
    df_layer4
    .groupby(["PeriodDate", "PlantName"], as_index=False)
    .agg(agg_dict)
)

# Rename columns to match Layer-2 naming
df_layer2 = df_layer2.rename(columns={
    "BookedHours": "Sum_BookedHours_L4",
    "FullTimeEquivalents": "Max_FTE_L4",
    "TheoreticalAttendance": "Sum_TheoreticalAttendance_L4",
    "NormalAttendance": "Sum_NormalAttendance_L4",
    "OwnAttendance": "Sum_OwnAttendance_L4",
    "SickLeaveHours": "Sum_SickLeaveHours_L4",
    "VacationHours": "Sum_VacationHours_L4",
    "OvertimeHours": "Sum_OvertimeHours_L4",
    "ShiftToFromOtherDepartment": "Sum_ShiftToFromOtherDepartment_L4",
    "HiredPersonnelHours": "Sum_HiredPersonnelHours_L4",
    "TemporaryWorkers": "Sum_TemporaryWorkers_L4",
    "WorkingDays": "Avg_WorkingDays_L4",
    "OutsourcedHours": "Sum_OutsourcedHours_L4",
    "CostCenterCost": "Sum_CostCenterCost_L4",
    "PersonnelCost": "Sum_PersonnelCost_L4",
    "DepreciationCost": "Sum_DepreciationCost_L4",
    "EnergyCost": "Sum_EnergyCost_L4",
    "CostOfWorkforce": "Sum_CostOfWorkforce_L4",
    "CostOfWorkforceFactorized": "Sum_CostOfWorkforceFactorized_L4",
    "OutsourcedServicesDirectCost": "Sum_OutsourcedServicesDirectCost_L4",
    "UnitsProduced": "Sum_UnitsProduced_L4"
})

print(f"Layer 2 aggregation completed: {df_layer2.shape}")

static_cols = [
    "PlantStatus",
    "ProductionArea",
    "Currency"
]

df_static = (
    df_layer4
    .groupby(["PeriodDate", "PlantName"], as_index=False)[static_cols]
    .first()
)

df_layer2 = df_layer2.merge(
    df_static,
    on=["PeriodDate", "PlantName"],
    how="left"
)

# ---------------------------------------------------------
# 8.3 Recalculate KPIs on Layer 2
# ---------------------------------------------------------
print("\n--- Recalculating KPIs on Layer 2 ---")

# Cost per Booked Hour
df_layer2["CostPerBookedHour"] = np.where(
    df_layer2["Sum_BookedHours_L4"] > 0,
    df_layer2["Sum_CostCenterCost_L4"] * 1000 / df_layer2["Sum_BookedHours_L4"],
    np.nan
)

# Hours per Unit
df_layer2["HoursPerUnit"] = np.where(
    df_layer2["Sum_UnitsProduced_L4"] > 0,
    (
        df_layer2["Sum_BookedHours_L4"]
        + df_layer2.get("Sum_OutsourcedHours_L4", 0)
    ) / df_layer2["Sum_UnitsProduced_L4"],
    np.nan
)

#Attendance(h)
df_layer2["Attendance(h)"] = (
    df_layer2.get("Sum_NormalAttendance_L4", 0)
    + df_layer2.get("Sum_ShiftToFromOtherDepartment_L4", 0)
    + df_layer2.get("Sum_OvertimeHours_L4", 0)
    + df_layer2.get("Sum_HiredPersonnelHours_L4", 0)
)

#SickLeave(%)
df_layer2["SickLeave(%)"] = np.where(
    df_layer2.get("Sum_TheoreticalAttendance_L4", 0) > 0,
    df_layer2.get("Sum_SickLeaveHours_L4", 0)
    / df_layer2.get("Sum_TheoreticalAttendance_L4", 0),
    np.nan
)

#EfficiencyOfAttendance
df_layer2["EfficiencyOfAttendance(%)"] = np.where(
    df_layer2["Attendance(h)"] > 0,
    df_layer2.get("Sum_BookedHours_L4", 0) / df_layer2["Attendance(h)"],
    np.nan
)

#Flexibility(%)
numerator = (
    df_layer2.get("Sum_ShiftToFromOtherDepartment_L4", 0)
    + df_layer2.get("Sum_OvertimeHours_L4", 0)
    + df_layer2.get("Sum_HiredPersonnelHours_L4", 0)
    + df_layer2.get("Sum_OutsourcedHours_L4", 0)
)

denominator = (
    df_layer2["Attendance(h)"]
    + df_layer2.get("Sum_OutsourcedHours_L4", 0)
)

df_layer2["Flexibility(%)"] = np.where(
    denominator > 0,
    numerator / denominator,
    np.nan
)

print("KPI recalculation finished.")

# ---------------------------------------------------------
# 8.4 Save Layer 2 dataset
# ---------------------------------------------------------
output_layer2_path = DATA_DIR / "05_imputed" / "gpr_ppr_layer_2_imputed.parquet"
df_layer2.to_parquet(output_layer2_path, index=False)

print(f"\nLayer 2 dataset successfully saved to:")
print(output_layer2_path)
print(f"Rows: {len(df_layer2)}, Columns: {len(df_layer2.columns)}")

