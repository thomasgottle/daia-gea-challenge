import pandas as pd 
import numpy as np
import os
from pathlib import Path

"""
Summary of code:
1. Raw csv file is loaded from folder "01_data/01_source_raw"
2. Data types for columns are added and columns due to our focus are selected
3. The missing values of some (but not all) KPIs from our approach are filled with zero. We took that as an assumption from the GEA input.
4. The structured file is saved the .parquet format in the folder "01_data/02_structured"
"""

#-------------------------------------------------
# 1. Access Data
#-------------------------------------------------

#Path to CSV file
CURRENT_FILE = Path(__file__).resolve()
PROJECT_ROOT = CURRENT_FILE.parents[3]
DATA_DIR = PROJECT_ROOT / "01_data"
csv_path = DATA_DIR / "01_source_raw" / "gp_perfman_lab.raw.gpr_ppr_raw_full.csv"

#Read in CSV file and separate columns

df_raw = pd.read_csv(
        csv_path,
        sep=",",
        header = 0,
        encoding = "utf-8-sig"
)
#-------------------------------------------------
# 2. Change column type and select metrics/KPIs
#-------------------------------------------------

# Defines the types and drops the columns which are commented
string_cols = [
    "DBKey",
    "Period",
    "VType",
    "Plant",
    #"DirInd",
    "Curr",
     "Valid",
    "ValidTo",
    "ValidFrom",
    "L3_ProdArea",
    "L4_Manufacturing",
    "ReportST",
    # "Comment02",
    # "PlantPeriodVType",
    # "CurrPeriodVType_c",
    # "Compliance Asset Id",
    # "Content Type",
    # "App Created By",
    # "App Modified By",
    # "Workflow Instance ID",
    # "File Type",
    # "Created By",
    # "Modified By",
    # "URL Path",
    # "Path",
    # "Item Type",
    # "Encoded Absolute URL",
]
int_cols = [
    "ID",
    "YYYY",
     "LayerID",
    "LayerStufe",
    "L2ID",
     "L3ID",
     "L4ID",
     "L4ID_c",
     "L3ID_c",
     "L2ID_c",
     "LID",
]
double_cols = [
    #"CheckSumGP",
    #"CheckSum",
    #"KFGDe_Mach",
    #"KFGDe_HpSh",

    # --- KPIs & metrics of our focus ---
    "KFPHe_Book",
    "KFGDe_FTEs",
    "KFAHc_ThAt",
    "KFAHc_norAtte",
    "KFAHc_ownAtte",
    "KFAHe_Sick",
    "KFAHe_Vaca",
    "KFAHe_Over",
    "KFAHe_Boro",
    "KFAHe_Hire",
    "KFAHc_Temps",
    "KFGDe_Days",
    "KFPHe_Budg",
    "KFPHe_Outs",

    "KFPCe_CCCo",
    "KFPCe_PerC",
    "KFPCe_Depr",
    "KFPCe_EneC",
    "KFGDe_CoWs",
    "KFPCe_CWfd",
    "KFPCe_OsSd",

    "KFPOe_Prod",

    "KFAHc_Atte",
    "KFAHc_Effi",
    "KFAHc_FlxP",
    "KFAHc_SicP",

    # --- further removed KPIs & metrics ---
    #"KFPHe_PrPl",
    #"KFPHe_Maxi",
    #"KFPOe_Time",
    #"KFPCe_HrAp",
    #"KFPCe_MatC",
    #"KFPCe_Perf",
    #"KFPCe_CoAb",
    #"KFQHe_DSTo",
    #"KFQHe_DSoT",
    #"KFQHe_ClaS",
    #"KFQHe_ClfS",
    #"KFQHe_WarC",
    #"KFQHe_Qual",
    #"KFQHe_LDAc",
    #"KFQHe_LDay",
    #"KFPHe_PrPl_1",
    #"KFPHe_PrPl_2",
    #"KFPHe_PrPl_3",
    #"KFPHe_PrPl_4",
    #"KFPHe_PrPl_5",
    #"KFPHe_PrPl_6",
    #"KFQHe_Sale",
    #"KFPHc_BvP",
    #"KFPHc_UvP",
    #"KFPHc_UvM",
    #"KFPOc_Prod",
    #"KFPOc_CDPP",
    #"KFPCc_HrCa",
    #"KFPCc_MC_h",
    #"KFPCc_Pe_h",
    #"KFPCc_Pe_a",
    #"KFPCc_CoAb",
    #"KFQHc_SuDP",
    #"KFQHc_SCvD",
    #"KFQHc_WCvS",
    #"KFQHc_QCvS",
    #"KFPHc_Prod",
    #"KFPCe_HrAv",
    #"KFQHe_Inve",
    #"KFQHe_WIP",
    #"KFPHe_Plan_1",
    #"KFPHe_Plan_2",
    #"KFPHe_Plan_3",
    #"KFPHe_Plan_4",
    #"KFPHe_Plan_5",
    #"KFPHe_Plan_6",
    #"KFGDe_FTHR",
    #"KFPCe_Supp",
    #"KFPCe_RepW",
    #"KFPCe_RLLB",
]
timestamp_cols = [#"Modified", 
                #"Created"
                ]


# keep only columns that actually exist in the DF (safe against missing)
def exists(c):
    return c in df_raw.columns


int_cols = [c for c in int_cols if exists(c)]
double_cols = [c for c in double_cols if exists(c)]
timestamp_cols = [c for c in timestamp_cols if exists(c)]
string_cols = [c for c in string_cols if exists(c)]

# Select only identified columns
keep_cols = int_cols + double_cols + timestamp_cols + string_cols
df_raw = df_raw[keep_cols]

#Casts
for c in int_cols:
    df_raw[c] = pd.to_numeric(df_raw[c], errors="coerce").astype("Int64")

for c in double_cols:
    df_raw[c] = pd.to_numeric(df_raw[c], errors="coerce")

for c in timestamp_cols:
    df_raw[c] = pd.to_datetime(df_raw[c], errors="coerce")

for c in string_cols:
    df_raw[c] = df_raw[c].astype("string")

#-------------------------------------------------
# 3. Fill missing values for those metrics with zero (Input GEA)
#-------------------------------------------------

fill_zero_cols = [
    "KFAHe_Vaca", "KFAHe_Sick", "KFAHe_Boro",
    "KFAHe_Over", "KFAHe_Hire",
    "KFPHe_Outs",
    "KFPOe_Time", "KFPOe_Prod",
    "KFPCe_CCCo", "KFPCe_PerC",
    "KFPCe_Depr", "KFPCe_EneC",
    "KFPCe_CWfd", "KFPCe_OsSd",
    "KFPCe_RepW", "KFPCe_RLLB",
    "KFPCe_Supp"
]

fill_zero_cols = [c for c in fill_zero_cols if c in df_raw.columns]
df_raw[fill_zero_cols] = df_raw[fill_zero_cols].fillna(0)

#-------------------------------------------------
# 4. Export the structured file in .parquet format (high loading speed)
#-------------------------------------------------

output_dir = DATA_DIR / "02_structured"
output_dir.mkdir(parents=True, exist_ok=True)

output_path = output_dir / "gpr_ppr_structured.parquet"

df_raw.to_parquet(output_path, index=False)

print(f"Structured dataset saved to: {output_path}")

