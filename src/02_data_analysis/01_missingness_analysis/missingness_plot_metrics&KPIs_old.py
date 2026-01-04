import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
from pathlib import Path

"""
This notebook creates a missingness heatmap having the metrics & KPIs on the x-axis and the list of plants on the y-axis
=> Aim: Figure out, which variables experience what degree of missingness for which plants
"""
#-------------------------------------------------
# 1. Access Data
#-------------------------------------------------

CURRENT_FILE = Path(__file__).resolve()
PROJECT_ROOT = CURRENT_FILE.parents[3]
DATA_DIR = PROJECT_ROOT / "data"
file_path = DATA_DIR / "03_curated" / "gpr_ppr_curated_layer_4.parquet"

df_curated = pd.read_parquet(file_path)

# Filter for ACTIVE plants only 
df_curated = df_curated[df_curated["PlantStatus"] == "active"].copy()

#-------------------------------------------------
# 2. Create missingness heatmap 
#-------------------------------------------------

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

# Only keep relevant columns (metadata and structural removed)
cols_needed = ["PlantName"] + analysis_vars
df_miss = df_curated[cols_needed].copy()

# Missingness in %
missingness_by_plant = (
    df_miss
    .groupby("PlantName")
    .apply(lambda x: x.isna().mean() * 100)
)

plt.figure(figsize=(18, 10))

plt.imshow(
    missingness_by_plant,
    aspect="auto"
)

plt.colorbar(label="Missingness (%)")

plt.xticks(
    ticks=range(len(missingness_by_plant.columns)),
    labels=missingness_by_plant.columns,
    rotation=45,
    ha="right"
)

plt.yticks(
    ticks=range(len(missingness_by_plant.index)),
    labels=missingness_by_plant.index
)

plt.title("Missingness of Key Variables by Plant")
plt.xlabel("Variables")
plt.ylabel("Plant")

plt.tight_layout()
plt.show()
