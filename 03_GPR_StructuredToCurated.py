# Databricks notebook source
# SILVER TO GOLD: CALCULATIONS AND TRANSFORMATIONS

#-------------------------------------------------
# 0. Setup
#-------------------------------------------------

# Import libraries
import pandas as pd
import numpy as np
from pyspark.sql import functions as F

# Get environment parameter
#env = dbutils.widgets.get("Environments")

#-------------------------------------------------
# 1. Access Data
#-------------------------------------------------

df_str = spark.read.table("gp_perfman_int.str.gpr_ppr_str_group_12")

#-------------------------------------------------
# 2. Preprocessing & Transformation
#-------------------------------------------------

#--- 2.1 Add PeriodDate ---

# as last day of month from Period column (YYYY/MM)
df_str = df_str.withColumn(
    "PeriodDate",
    F.last_day(
        F.make_date(
            F.substring("Period", 1, 4).cast("int"),  # YYYY
            F.substring("Period", 6, 2).cast("int"),  # MM
            F.lit(1),
        )
    ),
)

#--- 2.2 Rename columns ---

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
    "KFPHe_Budg": "BudgetedHours",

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

    "KFPCe_OsSd":"OutsourcedServices",
    "KFPCe_CWfd":"ContingentWorkforce",


    # Quality & Reliability Metrics
    "KFQHc_SuDP": "SupplierDefectPercentage",
    "KFQHc_SCvD": "ScrapConversionDefect",
    "KFQHc_WCvS": "WarrantyCostVsSales",
    "KFQHc_QCvS": "QualityCostVsSales"
}

for old_name, new_name in renamed_columns.items():
    df_str = df_str.withColumnRenamed(old_name, new_name)


#2.3 Plant active & inactive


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

expr = F.col("PlantName")
for old, new in plant_name_mapping.items():
    expr = F.when(F.col("PlantName") == old, new).otherwise(expr)

df_str = df_str.withColumn("PlantName", expr)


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

#PlantStatus-column 
df_str = df_str.withColumn(
    "PlantStatus",
    F.when(F.col("PlantName").isin(active_plants), "active")
     .when(F.col("PlantName").isin(inactive_plants), "inactive")
     .otherwise("unknown")
)

#Active / Inactive Views für Analyse
df_active = df_str.filter(F.col("PlantStatus") == "active")
df_inactive = df_str.filter(F.col("PlantStatus") == "inactive")

#Data-Quality-Check
df_str.select("PlantName", "PlantStatus") \
      .distinct() \
      .orderBy("PlantStatus", "PlantName") \
      .show(200, truncate=False)



#--- 2.4 Transformations into layers ---

#--- 2.4.1 Filtering data ---

# Filtering the data to Layer 2
df_layer2 = df_str.filter(
    (df_str.LayerLevel == "2.00000000000000") & (df_str.VersionType == "Actual")          #
)
# Filtering the data to Layer 3
df_layer3 = df_str.filter(
    (df_str.LayerLevel == "3.00000000000000") & (df_str.VersionType == "Actual")
)
# Filtering the data to Layer 4
df_layer4 = df_str.filter(
    (df_str.LayerLevel == "4.00000000000000") & (df_str.VersionType == "Actual")
)
# Filtering the data to Layer BU 
df_layerBU = df_str.filter(df_str.VersionType == "Budget")

#--- 2.3.2 Transformations on layer level

# In placeholder df_layer2 = df_layer2.withColumns({ })
# In placeholder df_layer4 = df_layer4.withColumns({ })






#-------------------------------------------------
# 3. Save Data
#-------------------------------------------------

# Save the gpr_PPR_layer2
df_layer2.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(
    "gp_perfman_int.cur.gpr_ppr_cur_layer2__group_12"
)
# Save the gpr_PPR_layer3
df_layer3.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(
    "gp_perfman_int.cur.gpr_ppr_cur_layer3__group_12"
)
# Save the gpr_PPR_layer4
df_layer4.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(
    "gp_perfman_int.cur.gpr_ppr_cur_layer4__group_12"
)
### Save the gpr_PPR_layerBU
df_layerBU.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(
    "gp_perfman_int.cur.gpr_ppr_cur_layerbu__group_12"
)

# COMMAND ----------

# MAGIC %md Layer 2
# MAGIC

# COMMAND ----------

#

# COMMAND ----------

df_l2 = spark.read.table("gp_perfman_int.cur.gpr_ppr_cur_layer2__group_12")
display(df_l2)


# COMMAND ----------

# MAGIC %md
# MAGIC Layer 3

# COMMAND ----------

df_l3 = spark.read.table("gp_perfman_int.cur.gpr_ppr_cur_layer3__group_12")
display(df_l3)



# COMMAND ----------

# MAGIC %md
# MAGIC Layer 4

# COMMAND ----------

df_l4 = spark.read.table("gp_perfman_int.cur.gpr_ppr_cur_layer4__group_12")
display(df_l4)

# COMMAND ----------

# MAGIC %md
# MAGIC

# COMMAND ----------

# MAGIC %md
# MAGIC Layer BU (Budget)

# COMMAND ----------

df_bu = spark.read.table("gp_perfman_int.cur.gpr_ppr_cur_layerbu__group_12")
display(df_bu)


# COMMAND ----------



# COMMAND ----------

df_bu = spark.read.table("gp_perfman_int.cur.gpr_ppr_cur_layerbu__group_12")
display(df_bu)

# COMMAND ----------

df_str.select("PlantName", "PlantStatus") \
      .distinct() \
      .orderBy("PlantStatus", "PlantName") \
      .show(200, truncate=False)