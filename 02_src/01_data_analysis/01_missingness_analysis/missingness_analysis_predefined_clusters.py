import pandas as pd 
import numpy as np
import matplotlib
from pathlib import Path
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt

"""
This code file investigates the missingness of all metrics and KPIs across the predefined thematic clusters:
1. Workforce & Personnel
2. Production & Capacity
3. Financial & Cost
4. Quality & Reliability
5. Operational Efficiency
6. Inventory & Planning
"""

#Path to CSV file
CURRENT_FILE = Path(__file__).resolve()
PROJECT_ROOT = CURRENT_FILE.parents[3]
DATA_DIR = PROJECT_ROOT / "01_data"
csv_path = DATA_DIR / "01_source_raw" / "gp_perfman_lab.raw.gpr_ppr_raw.csv"

#Read in CSV file and separate columns

df = pd.read_csv(
        csv_path,
        sep=",",
        header = 0,
        encoding = "utf-8-sig"
)

metadata_cols = [
    "ID",
    "DBKey",
    "YYYY",
    "Period",
    "VType",
    "Plant",
    "LayerID",
    "LayerStufe",
    "DirInd",
    "Curr",
    "L2ID",
    "L3ID",
    "L4ID",
    "CheckSumGP",
    "Valid",
    "ValidTo",
    "ValidFrom",
    "L4ID_c",
    "L3ID_c",
    "L2ID_c",
    "LID",
    "CheckSum",
    "L3_ProdArea",
    "L4_Manufacturing",
    "ReportST",
    "Comment02",
    "PlantPeriodVType",
    "CurrPeriodVType_c",
    "Compliance_Asset_Id",
]

workforce_cols = [
    "KFGDe_HpSh",
    "KFGDe_FTEs",
    "KFGDe_Days",
    "KFAHe_Vaca",
    "KFAHe_Sick",
    "KFAHe_Boro",
    "KFAHe_Over",
    "KFAHe_Hire",
    "KFPHe_Book",
    "KFPHe_PrPl",
    "KFPHe_Budg",
    "KFPHe_Outs",
    "KFAHc_ThAt",
    "KFAHc_norAtte",
    "KFAHc_ownAtte",
    "KFAHc_Atte",
    "KFAHc_FlxH",
    "KFAHc_Effi",
    "KFAHc_FlxP",
    "KFAHc_SicP",
    "KFPHc_BvP",
    "KFPHc_UvP",
    "KFPHc_UvM",
    "KFAHc_Temps",
    "KFGDe_FTHR",
]

production_capacity_cols = [
    "KFGDe_Mach",
    "KFPHe_Maxi",
    "KFPOe_Prod",
    "KFPOe_Time",
    "KFPOc_Prod",
    "KFPOc_CDPP",
    "KFPCc_HrCa",
    "KFPCc_MC_h",
    "KFPCc_Pe_h",
    "KFPCc_Pe_a",
    "KFPCc_CoAb",
]

financial_cost_cols = [
    "KFPCe_CCCo",
    "KFPCe_HrAp",
    "KFPCe_MatC",
    "KFPCe_CoAb",
    "KFPCe_PerC",
    "KFPCe_Depr",
    "KFPCe_EneC",
    "KFGDe_CoWs",
    "KFPCe_HrAv",
    "KFPCe_CWfd",
    "KFPCe_OsSd",
    "KFPCe_Supp",
    "KFPCe_RepW",
    "KFPCe_RLLB",
]

quality_cols = [
    "KFQHe_DSTo",
    "KFQHe_DSoT",
    "KFQHe_ClaS",
    "KFQHe_ClfS",
    "KFQHe_WarC",
    "KFQHe_Qual",
    "KFQHc_SuDP",
    "KFQHc_SCvD",
    "KFQHc_WCvS",
    "KFQHc_QCvS",
]

operational_efficiency_cols = [
    "KFPCe_Perf",
    "KFQHe_LDAc",
    "KFQHe_LDay",
]

inventory_planning_cols = [
    "KFQHe_Sale",
    "KFQHe_Inve",
    "KFQHe_WIP",
    "KFPHe_Plan_1",
    "KFPHe_Plan_2",
    "KFPHe_Plan_3",
    "KFPHe_Plan_4",
    "KFPHe_Plan_5",
    "KFPHe_Plan_6",
]


# Dictionary mit allen relevanten Kategorien (ohne Metadata)
category_dict = {
    "Workforce & Personnel": workforce_cols,
    "Production & Capacity": production_capacity_cols,
    "Financial & Cost": financial_cost_cols,
    "Quality & Reliability": quality_cols,
    "Operational Efficiency": operational_efficiency_cols,
    "Inventory & Planning": inventory_planning_cols,
}

missingness_results = {}

for category, cols in category_dict.items():
    existing_cols = [c for c in cols if c in df.columns]

    if len(existing_cols) == 0:
        print(f"Skipping {category} (no columns found)")
        continue

    total_values = df.shape[0] * len(existing_cols)
    missing_values = df[existing_cols].isna().sum().sum()

    missingness_results[category] = (missing_values / total_values) * 100


# In DataFrame umwandeln für einfaches Plotten
missingness_df = (
    pd.DataFrame.from_dict(
        missingness_results,
        orient="index",
        columns=["Missingness (%)"]
    )
    .sort_values("Missingness (%)", ascending=False)
)

# Plot
plt.figure(figsize=(10, 6))
plt.barh(
    missingness_df.index,
    missingness_df["Missingness (%)"]
)

plt.xlabel("Missingness (%)")
plt.title("Data Missingness per Variable Category")
plt.gca().invert_yaxis()  # höchste Missingness oben
plt.tight_layout()
print(missingness_df)
plt.show()













