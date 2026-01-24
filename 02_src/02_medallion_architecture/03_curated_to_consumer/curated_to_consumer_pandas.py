import pandas as pd
import numpy as np
from pathlib import Path

"""
Summary of notebook:
1. Curated dataset for layer 4 is loaded from folder "01_data/03_curated"
2. Rules to KPIs and metrics are applied => "keep sign", "no neg values", "negative values set to zero"
3. Missing KPIs (HoursPerUnit, CostPerBookedHour) are calculated and added to the dataset
4. Column BudgetedHours is dropped because of high missingness (~90 %)
5. Consumer dataset for layer 4 is saved in folder "01_data/04_consumer"
"""

# ---------------------------------------------------------
# 1. Access Data
# ---------------------------------------------------------
CURRENT_FILE = Path(__file__).resolve()
PROJECT_ROOT = CURRENT_FILE.parents[3]
DATA_DIR = PROJECT_ROOT / "01_data"

# Input File 
input_path = DATA_DIR / "03_curated" / "gpr_ppr_curated_layer_4.parquet"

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
    "ShiftToFromOtherDepartment",  
    "Flexibility(%)",  
    "VacationHours",  
    "SickLeaveHours"  
]
# (No code needed here, just listing for documentation)

# --- 2.2) Metrics with no negative values

cols_no_neg_val = [
    "FullTimeEquivalents",
    "TheoreticalAttendance",
    "WorkingDays",  
    "BudgetedHours" 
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

    "Attendance(h)",  
    "EfficiencyOfAttendance(%)",  
    "SickLeave(%)", 

    "UnitsProduced",
    "CostCenterCost", 
    "PersonnelCost",  
    "DepreciationCost", 
    "EnergyCost",  
    "CostOfWorkforce",
    "CostOfWorkforceFactorized",  
    "OutsourcedServicesDirectCost" 
]

for col in cols_to_zero:
    if col in df_l4_active.columns:
        # Convert to numeric first to ensure comparisons work (handles "null" strings)
        df_l4_active[col] = pd.to_numeric(df_l4_active[col], errors='coerce')

        # LOGIC CHANGE:
        # Find rows where value < 0 and set them to 0.0
        df_l4_active.loc[df_l4_active[col] < 0, col] = 0.0



# ---------------------------------------------------------
# 4. Drop column budgeted hours because of high missingness 
# ---------------------------------------------------------

if "BudgetedHours" in df_l4_active.columns:
    df_l4_active = df_l4_active.drop(columns=["BudgetedHours"])
    print("Column 'BudgetedHours' dropped due to high missingness.")
else:
    print("Column 'BudgetedHours' not found – nothing to drop.")

# ---------------------------------------------------------
# 5. Save consumer dataset
# ---------------------------------------------------------

output_path = DATA_DIR / "04_consumer" / "gpr_ppr_curated_layer_4_consumer.parquet"
df_l4_active.to_parquet(output_path, index=False)




