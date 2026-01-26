import pandas as pd
import numpy as np
import os
from pathlib import Path
import matplotlib.pyplot as plt

"""
This code file investigates the missingess of all metrics and KPIs of our scope for layer 2, 3 and 4 separately
"""

#-------------------------------------------------
# 1. Access Data => load curated dataset for layer 2, 3 & 4 separately
#-------------------------------------------------

CURRENT_FILE = Path(__file__).resolve()
PROJECT_ROOT = CURRENT_FILE.parents[3]   
DATA_DIR = PROJECT_ROOT / "01_data"
path_layer2 = DATA_DIR / "03_curated" / "gpr_ppr_curated_layer_2.parquet"
path_layer3 = DATA_DIR / "03_curated" / "gpr_ppr_curated_layer_3.parquet"
path_layer4 = DATA_DIR / "03_curated" / "gpr_ppr_curated_layer_4.parquet"
df_curated_l2 = pd.read_parquet(path_layer2)
df_curated_l3 = pd.read_parquet(path_layer3)
df_curated_l4 = pd.read_parquet(path_layer4)

# -------------------------------------------------
# Helper definitions
# -------------------------------------------------

# Columns to analyze (by position: 12 to 34 inclusive)
COL_START = 12
COL_END = 35  # python slicing is exclusive

def get_analysis_columns(df):
    return df.columns[COL_START:COL_END]

def compute_missingness(df, cols):
    """
    Returns missingness per plant and variable (0/1 missing)
    """
    return df[cols].isna().astype(int)

#-------------------------------------------------
# 2. Missingness Analysis Layer 2
#-------------------------------------------------

# Filter active plants only
df_l2_active = df_curated_l2[
    df_curated_l2["PlantStatus"] == "active"
].copy()

analysis_cols_l2 = get_analysis_columns(df_l2_active)

# Missingness per column (share)
missingness_l2 = (
    df_l2_active[analysis_cols_l2]
    .isna()
    .mean()
    .sort_values(ascending=False)
)

#-------------------------------------------------
# 3. Missingness Analysis Layer 3
#-------------------------------------------------

df_l3_active = df_curated_l3[
    df_curated_l3["PlantStatus"] == "active"
].copy()

analysis_cols_l3 = get_analysis_columns(df_l3_active)

missingness_l3 = (
    df_l3_active[analysis_cols_l3]
    .isna()
    .mean()
    .sort_values(ascending=False)
)

#-------------------------------------------------
# 4. Missingness Analysis Layer 4
#-------------------------------------------------

df_l4_active = df_curated_l4[
    df_curated_l4["PlantStatus"] == "active"
].copy()

analysis_cols_l4 = get_analysis_columns(df_l4_active)

missingness_l4 = (
    df_l4_active[analysis_cols_l4]
    .isna()
    .mean()
    .sort_values(ascending=False)
)

#-------------------------------------------------
# 5. Missingness Heatmap – Layer 2 (percentage per plant)
#-------------------------------------------------

layer2_variables = [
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

    # KPIs
    "Attendance(h)",
    "EfficiencyOfAttendance(%)",
    "Flexibility(%)",
    "SickLeave(%)",
]

layer2_variables = [c for c in layer2_variables if c in df_l2_active.columns]

# Missingness percentage per plant
missingness_pct_l2 = (
    df_l2_active
    .groupby("PlantName")[layer2_variables]
    .apply(lambda x: x.isna().mean() * 100)
    .sort_index()
)

# Plot
plt.figure(
    figsize=(len(layer2_variables) * 0.5, len(missingness_pct_l2) * 0.35),
    constrained_layout=True
)

plt.imshow(missingness_pct_l2, aspect="auto", vmin=0, vmax=100)
plt.colorbar(label="Missingness (%)")

plt.yticks(
    range(len(missingness_pct_l2.index)),
    missingness_pct_l2.index
)
plt.xticks(
    range(len(layer2_variables)),
    layer2_variables,
    rotation=90
)

plt.title("Missingness Heatmap – Layer 2 (Active Plants, %)")
plt.xlabel("Variables")
plt.ylabel("Plant")

plt.show()

#-------------------------------------------------
# 6. Missingness Heatmap – Layer 3 (percentage per plant)
#-------------------------------------------------

df_l3_active = df_curated_l3[
    df_curated_l3["PlantStatus"] == "active"
].copy()

layer3_variables = [c for c in layer2_variables if c in df_l3_active.columns]

missingness_pct_l3 = (
    df_l3_active
    .groupby("PlantName")[layer3_variables]
    .apply(lambda x: x.isna().mean() * 100)
    .sort_index()
)

plt.figure(
    figsize=(len(layer3_variables) * 0.5, len(missingness_pct_l3) * 0.35),
    constrained_layout=True
)

plt.imshow(missingness_pct_l3, aspect="auto", vmin=0, vmax=100)
plt.colorbar(label="Missingness (%)")

plt.yticks(range(len(missingness_pct_l3.index)), missingness_pct_l3.index)
plt.xticks(range(len(layer3_variables)), layer3_variables, rotation=90)

plt.title("Missingness Heatmap – Layer 3 (Active Plants, %)")
plt.xlabel("Variables")
plt.ylabel("Plant")

plt.show()

#-------------------------------------------------
# 7. Missingness Heatmap – Layer 4 (percentage per plant)
#-------------------------------------------------

df_l4_active = df_curated_l4[
    df_curated_l4["PlantStatus"] == "active"
].copy()

layer4_variables = [c for c in layer2_variables if c in df_l4_active.columns]

missingness_pct_l4 = (
    df_l4_active
    .groupby("PlantName")[layer4_variables]
    .apply(lambda x: x.isna().mean() * 100)
    .sort_index()
)

plt.figure(
    figsize=(len(layer4_variables) * 0.5, len(missingness_pct_l4) * 0.35),
    constrained_layout=True
)

plt.imshow(missingness_pct_l4, aspect="auto", vmin=0, vmax=100)
plt.colorbar(label="Missingness (%)")

plt.yticks(range(len(missingness_pct_l4.index)), missingness_pct_l4.index)
plt.xticks(range(len(layer4_variables)), layer4_variables, rotation=90)

plt.title("Missingness Heatmap – Layer 4 (Active Plants, %)")
plt.xlabel("Variables")
plt.ylabel("Plant")

plt.show()