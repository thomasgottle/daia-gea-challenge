import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
from pathlib import Path

#-------------------------------------------------
# 1. Access Data
#-------------------------------------------------

CURRENT_FILE = Path(__file__).resolve()
PROJECT_ROOT = CURRENT_FILE.parents[3]
DATA_DIR = PROJECT_ROOT / "data"
file_path = DATA_DIR / "03_curated" / "gpr_ppr_structured_active_layer_4.parquet"

df_curated = pd.read_parquet(file_path)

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
    "ContingentWorkforceCost",
    "ContingentWorkforceDirectCost",
    "OutsourcedServicesDirectCost",

    # Production related
    "UnitsProduced",
]

# Nur relevante Spalten behalten
cols_needed = ["PlantName"] + analysis_vars
df_miss = df_curated[cols_needed].copy()

# Missingness in %
missingness_by_plant = (
    df_miss
    .groupby("PlantName")
    .apply(lambda x: x.isna().mean() * 100)
)

# Optional: Standorte mit extrem wenigen Beobachtungen rausfiltern
missingness_by_plant = missingness_by_plant.loc[
    missingness_by_plant.notna().sum(axis=1) > 3
]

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
