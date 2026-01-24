import pandas as pd
import numpy as np
from pathlib import Path

"""
Notebook calculates the number and the share of negative values for each metric/KPI

=> The resulting file is saved in folder "01_data/03_curated" as "negative_values_summary_layer_4.csv."
"""

# ---------------------------------------------------------
# 1. Access Data
# ---------------------------------------------------------
CURRENT_FILE = Path(__file__).resolve()
PROJECT_ROOT = CURRENT_FILE.parents[3]
DATA_DIR = PROJECT_ROOT / "01_data"

# Input File (Curated Layer 4)
input_path = DATA_DIR / "03_curated" / "gpr_ppr_curated_layer_4.parquet"

#load dataframe
df_l4 = pd.read_parquet(input_path)

# ---------------------------------------------------------
# 2. Calculate negative values
# ---------------------------------------------------------

# --- 2.1) Remove columns with metadata ---

analysis_vars = [
    # Workforce and attendance
    "BookedHours",
    "FullTimeEquivalents",
    "TheoreticalAttendance",
    "NormalAttendance",
    "OwnAttendance",
    "SickLeaveHours",
    "VacationHours",
    "OvertimeHours",
    "ShiftToFromOtherDepartment",
    "HiredPersonnelHours",
    "TemporaryWorkers",
    "WorkingDays",
    "BudgetedHours",
    "OutsourcedHours",

    # Cost structure
    "CostCenterCost",
    "PersonnelCost",
    "DepreciationCost",
    "EnergyCost",
    "CostOfWorkforce",
    "CostOfWorkforceFactorized",
    "OutsourcedServicesDirectCost",

    # Production related
    "UnitsProduced",

    #KPIs
    "Attendance(h)",
    "EfficiencyOfAttendance(%)",
    "Flexibility(%)",
    "SickLeave(%)"
]

# --- 2.2) Only keep variables that actually exist in the dataframe ---
existing_vars = [c for c in analysis_vars if c in df_l4.columns]

missing_vars = set(analysis_vars) - set(existing_vars)
if missing_vars:
    print("Variables not found in Layer 4 and ignored:", missing_vars)

df_analysis = df_l4[existing_vars].copy()

# --- 2.3) Calculate negative values ---
results = []

for col in existing_vars:
    series = df_analysis[col]

    n_total = series.notna().sum()
    n_negative = (series < 0).sum()

    share_negative = n_negative / n_total if n_total > 0 else np.nan

    results.append({
        "Metric": col,
        "NegativeValues_Count": n_negative,
        "NegativeValues_Share": share_negative
    })

# --- 2.4) Create result dataframe ---
df_negative_summary = pd.DataFrame(results)
df_negative_summary = df_negative_summary.set_index("Metric")

# Optional: sort by share of negative values
df_negative_summary = df_negative_summary.sort_values(
    by="NegativeValues_Share",
    ascending=False
)

# ---------------------------------------------------------
# 3. Export results to CSV
# ---------------------------------------------------------

OUTPUT_DIR = DATA_DIR / "03_curated"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

output_path = OUTPUT_DIR / "negative_values_summary_layer_4.csv"

df_negative_summary.to_csv(output_path)

print(f"CSV file successfully saved to: {output_path}")

