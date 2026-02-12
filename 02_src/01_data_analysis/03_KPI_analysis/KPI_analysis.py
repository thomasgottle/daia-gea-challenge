import pandas as pd 
import numpy as np
import matplotlib
from pathlib import Path
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt

"""
Our subset of metrics and KPIs contains a list of 6 KPIs, which are the following:
=> Cost/booked hour, attendance hours, sick leave (%), hours per unit, efficiency of attendance, flexibility

Since four of these KPIs were already included in the dataset, we checked if they are calculated correctly
due to the Global Production Reporting of GEA. By doing that, we calculated the KPIs with the correct 
formula using the respective metrics and checked if the difference of the self-calculated value and the
values given by dataset is zero (or close to zero)
"""

#Path to CSV file
CURRENT_FILE = Path(__file__).resolve()
PROJECT_ROOT = CURRENT_FILE.parents[3]
DATA_DIR = PROJECT_ROOT / "01_data"
csv_path = DATA_DIR / "01_source_raw" / "gp_perfman_lab.raw.gpr_ppr_raw.csv"


df_raw = pd.read_csv(
        csv_path,
        sep=",",
        header = 0,
        encoding = "utf-8-sig"
)


#--- 2) Select and change column type ---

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

    # Metrics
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

    # KPIs
    "KFAHc_Atte",
    "KFAHc_Effi",
    "KFAHc_FlxP",
    "KFAHc_SicP",
]


# keep only columns that actually exist in the DF (safe against missing)
def exists(c):
    return c in df_raw.columns

int_cols = [c for c in int_cols if exists(c)]
double_cols = [c for c in double_cols if exists(c)]
string_cols = [c for c in string_cols if exists(c)]

# Select only identified columns
keep_cols = int_cols + double_cols + string_cols
df_raw = df_raw[keep_cols]

#Casts
for c in int_cols:
    df_raw[c] = pd.to_numeric(df_raw[c], errors="coerce").astype("Int64")

for c in double_cols:
    df_raw[c] = pd.to_numeric(df_raw[c], errors="coerce")

for c in string_cols:
    df_raw[c] = df_raw[c].astype("string")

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

# Filter to Layer 4
df_l4 = df_raw[df_raw["LayerStufe"] == 4].copy()

# Recalculation of the KPIs (attendance hours, sick percentage, efficiency of attendance, flexibility)

df_l4["KFAHc_Atte_calc"] = (
    df_l4["KFAHc_norAtte"]
    + df_l4["KFAHe_Boro"]
    + df_l4["KFAHe_Over"]
    + df_l4["KFAHe_Hire"]
)

df_l4["KFAHc_SicP_calc"] = np.where(
    df_l4["KFAHc_ThAt"] != 0,
    df_l4["KFAHe_Sick"] / (- df_l4["KFAHc_ThAt"]),
    np.nan
)

df_l4["KFAHc_Effi_calc"] = np.where(
    df_l4["KFAHc_Atte_calc"] != 0,
    df_l4["KFPHe_Book"] / df_l4["KFAHc_Atte_calc"],
    np.nan
)

df_l4["KFAHc_FlxP_calc"] = np.where(
    (df_l4["KFAHc_Atte_calc"] + df_l4["KFPHe_Outs"]) != 0,
    (
        df_l4["KFAHe_Boro"]
        + df_l4["KFAHe_Over"]
        + df_l4["KFAHe_Hire"]
        + df_l4["KFPHe_Outs"]
    ) / (df_l4["KFAHc_Atte_calc"] + df_l4["KFPHe_Outs"]),
    np.nan
)

df_l4["diff_Atte"] = df_l4["KFAHc_Atte"] - df_l4["KFAHc_Atte_calc"]
df_l4["diff_Effi"] = df_l4["KFAHc_Effi"] - df_l4["KFAHc_Effi_calc"]
df_l4["diff_FlxP"] = df_l4["KFAHc_FlxP"] - df_l4["KFAHc_FlxP_calc"]
df_l4["diff_SicP"] = df_l4["KFAHc_SicP"] - df_l4["KFAHc_SicP_calc"]


