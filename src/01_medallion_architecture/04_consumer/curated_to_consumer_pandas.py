import pandas as pd
import numpy as np
from pathlib import Path

"""
Summary of notebook:
1. 
2.
3.
"""

# ---------------------------------------------------------
# 1. Access Data
# ---------------------------------------------------------
CURRENT_FILE = Path(__file__).resolve()
PROJECT_ROOT = CURRENT_FILE.parents[3]
DATA_DIR = PROJECT_ROOT / "data"

# Input File (Curated Layer 4)
input_path = DATA_DIR / "03_curated" / "gpr_ppr_curated_layer_4.parquet"

# OUTPUT PATH (As requested)
# output_path = DATA_DIR / "03_curated" / "gpr_ppr_curated_layer_4_analytics_clean.parquet"
output_path = DATA_DIR / "03_curated" / "gpr_ppr_curated_layer_4_clean.parquet"

df_l4 = pd.read_parquet(input_path)

# Filter for ACTIVE plants only (as per your logic)
df_l4_active = df_l4[df_l4["PlantStatus"] == "active"].copy()

print(f"Data Loaded. Active Rows: {len(df_l4_active)}")

# ---------------------------------------------------------
# 2. Apply rules on metrics and KPIs
# ---------------------------------------------------------

# --- 2.1) GROUP 1: BALANCES / ACCOUNTS -> KEEP SIGN (Do nothing)

# Logic: Metrics have a mix of positive and negative values.
# Negative = Time off / Reduction,  Positive = Extra work.
# We DO NOT touch these columns.

cols_to_keep_signed = [
    "OvertimeHours",  
    "ShiftedHours",  
    "FlexibilityPercentage",  
    "VacationHours",  
    "SickLeaveHours"  
]
# (No code needed here, just listing for documentation)

# --- 2.2) Metrics with no negative values

cols_no_neg_val = [
    "FullTimeEquivalents",
    "TheoreticalAttendance",
    "WorkingDays",  
    "BudgetedHours",  
    "CostOfWorkforce",  
]
# (No code needed here, just listing for documentation)

# --- 2.3) GROUP 3: Incorrect negative values -> SET TO ZERO (0)

# Logic: These have very low negative percentages (<1%).
# We interpret negative values as "No Activity" or "No Cost" and set them to 0.

cols_to_zero = [
    "BookedHours",  
    "NormalAttendance", 
    "OwnAttendance", 
    "HiredPersonnelHours",  
    "TemporaryWorkers",  
    "OutsourcedHours",  

    "Attendance",  
    "Efficiency",  
    "SickPercentage", 

    
    "CostCenterCost", 
    "PersonnelCost",  
    "DepreciationCost", 
    "EnergyCost",  
    "CostOfWorkforceFactorized",  
    "OutsourcedServices" 
]

for col in cols_to_zero:
    if col in df_l4_active.columns:
        # Convert to numeric first to ensure comparisons work (handles "null" strings)
        df_l4_active[col] = pd.to_numeric(df_l4_active[col], errors='coerce')

        # LOGIC CHANGE:
        # Find rows where value < 0 and set them to 0.0
        df_l4_active.loc[df_l4_active[col] < 0, col] = 0.0

# ---------------------------------------------------------
# 3. Calculate the missing KPIs (Cost/booked hour, Hours per unit)
# ---------------------------------------------------------

# --- 3.1) Cost per Booked Hour
# Formula: CostCenterCost * 1000 / BookedHours

df_l4_active["CostPerBookedHour"] = np.where(
    df_l4_active["BookedHours"] > 0,
    df_l4_active["CostCenterCost"] * 1000 / df_l4_active["BookedHours"],
    np.nan
)

# --- 3.2) Hours per Unit
# Formula: (BookedHours + OutsourcedHours) / UnitsProduced

df_l4_active["HoursPerUnit"] = np.where(
    df_l4_active["UnitsProduced"] > 0,
    (df_l4_active["BookedHours"] + df_l4_active["OutsourcedHours"]) / df_l4_active["UnitsProduced"],
    np.nan
)

# ---------------------------------------------------------
# 4. Drop column budgeted hours because of high missingness 
# ---------------------------------------------------------

if "BudgetedHours" in df_l4_active.columns:
    df_l4_active = df_l4_active.drop(columns=["BudgetedHours"])
    print("Column 'BudgetedHours' dropped due to high missingness.")
else:
    print("Column 'BudgetedHours' not found – nothing to drop.")

# ---------------------------------------------------------
# 5. SAVE FINAL FILE
# ---------------------------------------------------------
df_l4_active.to_parquet(output_path, index=False)



# TODO:
# - check whether all metrics/KPIs are included in the rule application (done)
# - calculate missing KPIs (done)
# - drop column budgeted hours (done)
# - do all missing necessary steps from "curated to consumer"
<<<<<<< src/01_medallion_architecture/04_consumer/curated_to_consumer_pandas.py
# - apply the aggregations from layer 4 to layer 2 (another notebook might be necessary) => data imputation has to be done for this step
=======
# - apply the aggregations from layer 4 to layer 2 (another notebook might be necessary) => data imputation has to be done for this step



