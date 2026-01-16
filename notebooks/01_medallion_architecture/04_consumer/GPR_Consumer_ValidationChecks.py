import pandas as pd
import numpy as np
import json
from pathlib import Path

# ---------------------------------------------------------
# 1. SETUP & LOAD DATA
# ---------------------------------------------------------
# Adjust this path if necessary to match your project structure
CURRENT_FILE = Path(__file__).resolve()
PROJECT_ROOT = CURRENT_FILE.parents[3]
DATA_DIR = PROJECT_ROOT / "data"
input_path = DATA_DIR / "03_curated" / "gpr_ppr_curated_layer_4_clean.parquet"

print(f"Loading data from: {input_path}")
df_l4 = pd.read_parquet(input_path)

# Filter to ACTIVE plants only
df_l4_active = df_l4[df_l4["PlantStatus"] == "active"].copy()

# ---------------------------------------------------------
# 2. CONFIGURATION
# ---------------------------------------------------------
kpi_columns = [
    'UnitsProduced',
    'Attendance',
    'Efficiency',
    'SickPercentage',
    'FlexibilityPercentage',
]

negative_cols = [
    'FlexibilityPercentage',
]

required_cols = []
COLUMN_RULES = {}


# ---------------------------------------------------------
# 3. COMPUTE STATS FUNCTION
# ---------------------------------------------------------
def compute_stats(df, col):
    # Ensure column exists
    if col not in df.columns:
        return None

    # Convert to numeric and drop NaNs for accurate stats
    series = pd.to_numeric(df[col], errors='coerce').dropna()

    if series.empty:
        return None

    # Calculate Percentiles (Pandas is exact, unlike Spark's approxQuantile)
    q01 = series.quantile(0.01)
    q99 = series.quantile(0.99)

    # Mean and StdDev
    mean = series.mean()
    std = series.std()

    # Statistical proposal (Soft Limits)
    soft_min = mean - (2 * std)
    soft_max = mean + (2 * std)

    # RULE 1: Enforce no negative soft_min for KPIs that can't be negative
    if col not in negative_cols:
        soft_min = max(0, soft_min)

    # RULE 2: Determine absolute min (q01)
    # If the column allows negatives, we keep the actual q01.
    # If not, we floor it at 0.
    final_min = q01 if col in negative_cols else max(0, q01)

    return {
        "min": final_min,
        "max": q99,
        "soft_min": soft_min,
        "soft_max": soft_max
    }


# ---------------------------------------------------------
# 4. RUN LOOP & GENERATE JSON
# ---------------------------------------------------------
for col in kpi_columns:
    stats = compute_stats(df_l4_active, col)

    if stats:
        COLUMN_RULES[col] = {
            "type": "numeric",
            "allow_negative": col in negative_cols,
            "required": col in required_cols,
            "min": round(stats["min"], 2),
            "max": round(stats["max"], 2),
            "soft_min": round(stats["soft_min"], 2),
            "soft_max": round(stats["soft_max"], 2)
        }
    else:
        print(f"⚠️ Warning: Column '{col}' not found or empty.")

# Print the final JSON structure
print(json.dumps(COLUMN_RULES, indent=4))