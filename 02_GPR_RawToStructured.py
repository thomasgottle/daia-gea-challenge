# Databricks notebook source
# BRONZE TO SILVER: CASTING, TYPE CLEANING, SCHEMA NORMALIZATION, FILLING NULLS.

#-------------------------------------------------
# 0. Setup
#-------------------------------------------------

# Import libraries
from pyspark.sql import functions as F

# Get environment parameter
#env = dbutils.widgets.get("Environments")

#-------------------------------------------------
# 1. Access Data
#-------------------------------------------------

df_raw = spark.read.table("gp_perfman_int.raw.gpr_ppr_raw")

#-------------------------------------------------
# 2. Preprocessing & Transformation
#-------------------------------------------------

#--- 2.1 Select and change column type ---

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
    "KFGDe_HpSh",

    # Attendance Hours Definitions---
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
#Production cost
    "KFPCe_CCCo",
    "KFPCe_PerC",
    "KFPCe_Depr",
    "KFPCe_EneC",
    "KFGDe_CoWs",
    "KFPCe_CWfd",
    "KFPCe_OsSd",

    "KFPOe_Prod",

    # --- weiterhin auskommentiert ---
    "KFPHe_PrPl",
    #"KFPHe_Maxi",
    #"KFPOe_Time",
    "KFPCe_HrAp",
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
    "KFAHc_Atte",
    "KFAHc_FlxH",
    "KFAHc_Effi",
    "KFAHc_FlxP",
    "KFAHc_SicP",
    "KFPHc_BvP",
    "KFPHc_UvP",
    "KFPHc_UvM",
    #"KFPOc_Prod",
    #"KFPOc_CDPP",
    #"KFPCc_HrCa",
    #"KFPCc_MC_h",
    "KFPCc_Pe_h",
    "KFPCc_Pe_a",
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
timestamp_cols = ["Modified", "Created"]


# keep only columns that actually exist in the DF (safe against missing)
def exists(c):
    return c in df_raw.columns


int_cols = [c for c in int_cols if exists(c)]
double_cols = [c for c in double_cols if exists(c)]
timestamp_cols = [c for c in timestamp_cols if exists(c)]
string_cols = [c for c in string_cols if exists(c)]

# Select only identified columns
keep_cols = int_cols + double_cols + timestamp_cols + string_cols
df_raw = df_raw.select(*keep_cols)

# Casts
for c in int_cols:
    df_raw = df_raw.withColumn(c, F.col(f"`{c}`").cast("int"))

for c in double_cols:
    df_raw = df_raw.withColumn(c, F.col(f"`{c}`").cast("double"))

for c in timestamp_cols:
    df_raw = df_raw.withColumn(c, F.to_timestamp(F.col(f"`{c}`")))

for c in string_cols:
    df_raw = df_raw.withColumn(c, F.col(f"`{c}`").cast("string"))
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
for c in fill_zero_cols: df_raw = df_raw.withColumn(c, F.when(F.col(c).isNull(), 0).otherwise(F.col(c)))
     

#-------------------------------------------------
# 3. Save Data
#-------------------------------------------------

df_raw.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(
    "gp_perfman_int.str.gpr_ppr_str_group_12"
)

# COMMAND ----------

gpr_ppr_str = spark.read.table("gp_perfman_int.str.gpr_ppr_str_group_12")
display(gpr_ppr_str)

