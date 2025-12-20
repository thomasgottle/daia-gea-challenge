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

    # Workforce & Personnel Metrics
    "KFGDe_HpSh": "HoursPerShift",
    "KFGDe_FTEs": "FullTimeEquivalents",
    "KFGDe_Days": "WorkingDays",
    "KFAHc_ThAt": "TheoreticalAttendance",
    "KFAHc_norAtte": "NormalAttendance",
    "KFAHc_ownAtte": "OwnAttendance",
    "KFAHc_Atte": "Attendance",
    "KFAHc_FlxH": "FlexibleHours",
    "KFAHc_Effi": "Efficiency",
    "KFAHc_FlxP": "FlexibilityPercentage",
    "KFAHc_SicP": "SickPercentage",
    "KFPHc_BvP": "BookedVsPlan",
    "KFPHc_UvP": "UsedVsPlan",
    "KFPHc_UvM": "UsedVsMax",
    "KFAHc_Temps": "TemporaryWorkers",
    "KFAHe_Vaca": "VacationHours",
    "KFAHe_Sick": "SickLeaveHours",
    "KFAHe_Boro": "ShiftedHours",
    "KFAHe_Over": "OvertimeHours",
    "KFAHe_Hire": "HiredPersonnelHours",
    "KFPHe_Book": "BookedHours",
    "KFPHe_PrPl": "PreviousPlanHours",
    "KFPHe_Outs": "OutsourcedHours",

    # Production & Capacity Metrics
    "KFPOe_Prod": "UnitsProduced",
    "KFPOe_Time": "UnitsOnTime",
    "KFPOc_Prod": "ProducedUnitsCost",

    # Financial & Cost Metrics
    "KFPOc_CDPP": "CostPerProducedPiece",
    "KFPCc_HrCa": "HourlyCostAbsorption",
    "KFPCc_MC_h": "MaterialCostPerHour",
    "KFPCc_Pe_h": "PersonnelCostPerHour",
    "KFPCc_Pe_a": "PersonnelCostPerAbsorption",
    "KFPCe_CCCo": "CostCenterCost",
    "KFPCe_CoAb": "CostAbsorption",
    "KFPCe_PerC": "PersonnelCost",
    "KFPCe_Depr": "DepreciationCost",
    "KFPCe_EneC": "EnergyCost",
    "KFPCc_CoAb": "CostAbsorptionCalculated",
    "KFGDe_CoWs": "ContingentWorkforceCost",
    "KFPCe_HrAp": "HourlyAppliedCost",
    "KFPCe_MatC": "MaterialCost",
    "KFPCe_Perf": "Performance",

    # Quality & Reliability Metrics
    "KFQHc_SuDP": "SupplierDefectPercentage",
    "KFQHc_SCvD": "ScrapConversionDefect",
    "KFQHc_WCvS": "WarrantyCostVsSales",
    "KFQHc_QCvS": "QualityCostVsSales"
}

df_structured = df_structured.rename(columns=renamed_columns)

# --- 2.3) Save Dataset for plant name analysis ---

#save curated datasets
target_dir = PROJECT_ROOT / "notebooks" / "02_data_analysis" / "02_name_analysis"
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

# --- 2.7) Structuring in active and inactive plants ---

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

#split datasets based on active and inactive plants
df_structured_active = df_structured[
    df_structured["PlantName"].isin(active_plants)
].copy()

df_structured_inactive = df_structured[
    df_structured["PlantName"].isin(inactive_plants)
].copy()

#save dataset for plant analysis
curated_dir = DATA_DIR / "03_curated"
curated_dir.mkdir(parents=True, exist_ok=True)

active_path = curated_dir / "gpr_ppr_structured_active.parquet"
inactive_path = curated_dir / "gpr_ppr_structured_inactive.parquet"

df_structured_active.to_parquet(active_path, index=False)
df_structured_inactive.to_parquet(inactive_path, index=False)

#check whether split was performed correctly
all_known_plants = active_plants | inactive_plants

unknown_plants = (
    set(df_structured["PlantName"].unique()) - all_known_plants
)

print("Not classified plants:")
print(sorted(unknown_plants))

print("Rows in total:", len(df_structured))
print("Rows active:", len(df_structured_active))
print("Rows inactive:", len(df_structured_inactive))
print("Sum:", len(df_structured_active) + len(df_structured_inactive))

