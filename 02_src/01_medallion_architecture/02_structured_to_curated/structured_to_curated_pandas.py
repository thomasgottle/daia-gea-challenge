import pandas as pd
import numpy as np
import os
from pathlib import Path

"""
Summary of code:
1. Structured dataset is loaded from folder "01_data/02_structured"
2. Structured dataset is preprocessed and transformed (Columns are renamed, canonical naming is ensured, column for plant status 
   is added, dataset is divided to layers)
3. Curated dataset is saved to folder "01_data/03_curated"
"""

#-------------------------------------------------
# 1. Access Data
#-------------------------------------------------
CURRENT_FILE = Path(__file__).resolve()
PROJECT_ROOT = CURRENT_FILE.parents[3]   
DATA_DIR = PROJECT_ROOT / "01_data"
structured_path = DATA_DIR / "02_structured" / "gpr_ppr_structured.parquet"
df_structured = pd.read_parquet(structured_path)

#-------------------------------------------------
# 2. Preprocessing & Transformation
#-------------------------------------------------

# --- 2.1) Add PeriodDate ---

# Convert Period (YYYY/MM) to datetime at month start
df_structured["PeriodDate"] = pd.to_datetime(
    df_structured["Period"] + "/01",
    format="%Y/%m/%d",
    errors="coerce"
)

# Shift to last day of month
df_structured["PeriodDate"] = df_structured["PeriodDate"] + pd.offsets.MonthEnd(0)

# --- 2.2) Rename columns ---

renamed_columns = {

    # Metadata & Structural Information
    "ID": "RecordID",
    "DBKey": "DatabaseKey",
    "YYYY": "Year",
    "Period": "Period",
    "VType": "VersionType",
    "Plant": "PlantName",
    "LayerID": "LayerID",
    "LayerStufe": "LayerLevel",
    "Curr": "Currency",
    "L2ID": "Level2ID",
    "L3ID": "Level3ID",
    "L4ID": "Level4ID",
    "L4ID_c": "Level4Code",
    "L3ID_c": "Level3Code",
    "L2ID_c": "Level2Code",
    "LID": "LayerKey",
    "L3_ProdArea": "ProductionArea",
    "L4_Manufacturing": "ManufacturingSection",
    "ReportST": "ReportStatus",

    # 1) Workforce and attendance
    "KFPHe_Book": "BookedHours",
    "KFGDe_FTEs": "FullTimeEquivalents",
    "KFAHc_ThAt": "TheoreticalAttendance",
    "KFAHc_norAtte": "NormalAttendance",
    "KFAHc_ownAtte": "OwnAttendance",
    "KFAHe_Sick": "SickLeaveHours",
    "KFAHe_Vaca": "VacationHours",
    "KFAHe_Over": "OvertimeHours",
    "KFAHe_Boro": "ShiftToFromOtherDepartment",
    "KFAHe_Hire": "HiredPersonnelHours",
    "KFAHc_Temps": "TemporaryWorkers",
    "KFGDe_Days": "WorkingDays",
    "KFPHe_Budg": "BudgetedHours",
    "KFPHe_Outs": "OutsourcedHours",

    # 2) Cost structure
    "KFPCe_CCCo": "CostCenterCost",
    "KFPCe_PerC": "PersonnelCost",
    "KFPCe_Depr": "DepreciationCost",
    "KFPCe_EneC": "EnergyCost",
    "KFGDe_CoWs": "CostOfWorkforce",
    "KFPCe_CWfd": "CostOfWorkforceFactorized",
    "KFPCe_OsSd": "OutsourcedServicesDirectCost",

    # 3) Production related
    "KFPOe_Prod": "UnitsProduced",

    # 4) KPIs
    "KFAHc_Atte": "Attendance(h)",
    "KFAHc_Effi": "EfficiencyOfAttendance(%)",
    "KFAHc_FlxP": "Flexibility(%)",
    "KFAHc_SicP": "SickLeave(%)",
}


df_structured = df_structured.rename(columns=renamed_columns)

# --- 2.3) An interim dataset is saved for plant name analysis ---

#save curated datasets
target_dir = PROJECT_ROOT / "02_src" / "02_data_analysis" / "02_name_analysis"
target_dir.mkdir(parents=True, exist_ok=True)
plant_analysis_path = target_dir / "dataset_no_canonical_names.parquet"

df_structured.to_parquet(plant_analysis_path, index=False)

print(f"Plant analysis dataset has been saved to: {plant_analysis_path}")

# --- 2.4) Canonical Naming ---

plant_name_mapping = {
    "DE Ahaus": "Ahaus",
    "Bangalore": "Bangalore-Sep",
    "IT Colognola": "Colognola",
    "UK Eastleigh": "Eastleigh",
    "Galliera": "Galliera Veneta",
    "BE Halle": "Halle",
    "NZ Hamilton": "Hamilton-Avapac",
    "Hamilton": "Hamilton-Milfos",
    "US Hudson": "Hudson",
    "DE Huerth": "Huerth",
    "DE Kitzingen": "Kitzingen",
    "IT Peveragno": "Peveragno",
    "IT Sala Baganza": "Sala Baganza",
    "DK Soeborg": "Soeborg",
    "DK Svendborg": "Svendborg",
    "Tianjin": "Tianjin-SFT",
    "IT Torrebelvicino": "Torrebelvicino",
    "IN Vadodara": "Vadodara-FHT",
    "IN Vadodara-LPT": "Vadodara-LPT",
    "BE Wommelgem": "Wommelgem",
    "US York": "York",
}

df_structured["PlantName"] = (
    df_structured["PlantName"]
    .replace(plant_name_mapping)
)

# --- 2.5) Structuring in active and inactive plants ---

active_plants = {
    "Ahaus",
    "Bakel",
    "Bangalore-Sep",
    "Bangalore-VP",
    "Berlin",
    "Bönen",
    "Büchen",
    "Colognola",
    "Den Bosch",
    "Drummondville",
    "Eastleigh",
    "Galesville",
    "Galliera Veneta",
    "Halle",
    "Hamilton-Avapac",
    "Hamilton-Milfos",
    "Hudson",
    "Huerth",
    "Kempten",
    "Kirchberg",
    "Kitzingen",
    "Kolomna",
    "Koszalin",
    "Koszalin-CCEE",
    "Manfredonia",
    "Niederahr",
    "Oelde",
    "Oelde-Skids",
    "Parma",
    "Peveragno",
    "Prenzlau",
    "Sala Baganza",
    "Soeborg",
    "Suzhou-FHT",
    "Suzhou-LPT",
    "Suzhou-VP",
    "Svendborg",
    "Tianjin-FS",
    "Tianjin-FT",
    "Tianjin-SFT",
    "Torrebelvicino",
    "Uzzano S.Lucia - Montoni",
    "Uzzano Torricchio - Stiavelli",
    "Vadodara-FHT",
    "Vadodara-LPT",
    "Wallau",
    "Weert",
    "Wommelgem",
    "York",
}

inactive_plants = {
    "Bodenheim",
    "Dijon",
    "Frickenhausen",
    "Jaguariuna",
    "Klimovsk",
    "Krizevci",
    "Leeuwarden",
    "Quinto di Treviso",
    "Richmond",
    "Shijiazhuang-FHT",
    "Shijiazhuang-LPT",
    "Stribro",
    "Suzhou-Bock",
    "Tianjin-PEM",
    "Ullerslev",
    "CA Richmond",
    "CN Miyun",
    "CN Shanghai",
    "CN Shijiazhuang",
    "CN Shijiazhuang-FHT",
    "IT Castel Maggiore",
    "IT Pieve d'Alpago",
    "Koszalin-old",
    "NL Den Bosch",
    "Quinto",
    "RU Klimovsk",
    "SI Krizevci",
    "Shanghai",
    "Suzhou-FLC",
    "Vadodara",
    "Westmoreland",
    "ZA Cape Town",
}

# --- 2.6) Add PlantStatus column ---

df_structured["PlantStatus"] = "unknown"

df_structured.loc[
    df_structured["PlantName"].isin(active_plants),
    "PlantStatus"
] = "active"

df_structured.loc[
    df_structured["PlantName"].isin(inactive_plants),
    "PlantStatus"
] = "inactive"

overlap_plants = active_plants & inactive_plants
print("Plants classified as both active and inactive:", overlap_plants)

#save data for layer 2, 3 and 4

# --- 2.7) Split dataset by LayerLevel ---

# Ensure LayerLevel is numeric (defensive)
df_structured["LayerLevel"] = pd.to_numeric(
    df_structured["LayerLevel"], errors="coerce"
)

# Create layer-specific subsets
df_layer_2 = df_structured[
    df_structured["LayerLevel"] == 2
].copy()

df_layer_3 = df_structured[
    df_structured["LayerLevel"] == 3
].copy()

df_layer_4 = df_structured[
    df_structured["LayerLevel"] == 4
].copy()

#-------------------------------------------------
# 3. Save of curated dataset (layer level)
#-------------------------------------------------

layer_2_path = DATA_DIR / "03_curated" / "gpr_ppr_curated_layer_2.parquet"
layer_3_path = DATA_DIR / "03_curated" / "gpr_ppr_curated_layer_3.parquet"
layer_4_path = DATA_DIR / "03_curated" / "gpr_ppr_curated_layer_4.parquet"

df_layer_2.to_parquet(layer_2_path, index=False)
df_layer_3.to_parquet(layer_3_path, index=False)
df_layer_4.to_parquet(layer_4_path, index=False)
