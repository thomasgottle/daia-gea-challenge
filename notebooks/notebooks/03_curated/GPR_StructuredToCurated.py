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
env = dbutils.widgets.get("Environments")

#-------------------------------------------------
# 1. Access Data
#-------------------------------------------------

df_str = spark.read.table(f"{env}.str.gpr_PPR_str")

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

renamed_columns = {
    "KFGDe_HpSh": "HoursPerShift",
    "KFGDe_FTEs": "FTEs",
    "KFGDe_FTHR": "FTEsHR",        
    "KFGDe_Days": "Days",
    "KFAHe_Vaca": "VacationHours",
    "KFAHe_Sick": "SickHours",
    "KFAHe_Boro": "ShiftedHours",
    "KFAHe_Over": "OvertimeHours",
    "KFAHe_Hire": "ContingentHours",
    "KFAHc_ThAt": "TheoreticalAttendance",
    "KFAHc_norAtte": "NormalAttendance",
    "KFAHc_ownAtte": "OwnAttendance",
    "KFAHc_Atte": "Attendance",
    "KFAHc_FlxH": "FlexibilityHours",
    "KFAHc_Effi": "Efficiency",
    "KFAHc_FlxP": "FlexibilityPercent",
    "KFAHc_SicP": "SickPercent",
    "KFAHc_Temps": "Temps",
    "KFPHe_Book": "BookedHours",
    "KFPHe_PrPl": "PrePlannedHours",
    "KFPHe_PrPl_1": "PrePlannedHours+1",
    "KFPHe_PrPl_2": "PrePlannedHours+2",
    "KFPHe_PrPl_3": "PrePlannedHours+3",
    "KFPHe_PrPl_4": "PrePlannedHours+4",
    "KFPHe_PrPl_5": "PrePlannedHours+5",
    "KFPHe_PrPl_6": "PrePlannedHours+6",
    "KFPHe_Plan_1": "PlannedHours+1",
    "KFPHe_Plan_2": "PlannedHours+2",
    "KFPHe_Plan_3": "PlannedHours+3",
    "KFPHe_Plan_4": "PlannedHours+4",
    "KFPHe_Plan_5": "PlannedHours+5",
    "KFPHe_Plan_6": "PlannedHours+6",
    "KFPHe_Budg": "BudgetHours",
    "KFPHe_Maxi": "MaximizedHours",
    "KFPHc_BvP": "BookedPlannedRatio", 
    "KFPHc_UvP": "UtilizationBudgetedRatio",
    "KFPHc_UvM": "UtilizationMaximumRatio",
    "KFPHe_Outs": "OutsourcedHours",
    "KFPCe_HrAp": "HourlyRateApplied",
    "KFPCe_HrAv": "HourlyRateAveraged",
    "KFPCe_CCCo": "CostCenterCost",
    "KFPCe_CoAb": "CostAbsorption",
    "KFPCe_MatC": "MaterialCost",
    "KFPCe_Perf": "Performance",
    "KFPCe_PerC": "PersonnelCost",
    "KFPCe_Depr": "DepreciationCost",
    "KFPCe_EneC": "EnergyCost",
    "KFPCe_CWfd": "ContingentCost",
    "KFPCe_OsSd": "OutsourcingCost",
    "KFPCe_RepW": "RepairCost",
    "KFPCe_RLLB": "RentalAndLandCost",
    "KFPCe_Supp": "SuppliesCost",
    "KFPCc_HrCa": "HourlyRateCalculated",
    "KFPCc_CoAb": "CostAbsorption2",
    "KFPOe_Prod": "ProducedUnits",
    "KFPOc_Prod": "ProducedUnits2",
    "KFPOc_CDPP": "DeliveryPerformance",
    "KFPOe_Time": "OnTimeUnits",
    "KFQHe_Sale": "Sales",
    "KFQHe_Inve": "Inventory",
    "KFQHe_WIP": "WIP",
    "KFQHe_DSTo": "SuppliersDeliveries",
    "KFQHe_DSoT": "OnTimeSuppliersDeliveries",
    "KFQHe_ClaS": "ClaimsToSuppliers",
    "KFQHe_ClfS": "ClaimsFromCustomers",
    "KFQHe_WarC": "WarrantyCost",
    "KFQHe_Qual": "QualityCost",
    "KFQHe_IntQ": "InternalQuality",
    "KFQHe_IntF": "IntFailureRate",
    "KFQHe_QlyC": "QlyC",
    "KFQHe_LDAc": "LostDaysAccidents",
    "KFQHe_LDay": "LostDays",
    "KFQHc_SuDP": "SupplierDeliveryPerformance",
    "KFQHc_SCvD": "SupplierClaimsDeliveredRatio",
    "KFQHc_WCvS": "WarrantyPerformanceRatio",
    "KFQHc_QCvS": "QualityPerformanceRatio",
    "KFPHc_Prod": "ProductionHours"
}

for old_name, new_name in renamed_columns.items():
    df_str = df_str.withColumnRenamed(old_name, new_name)

#--- 2.3 Transformations into layers ---

#--- 2.3.1 Filtering data ---

# Filtering the data to Layer 2
df_layer2 = df_str.filter(
    (df_str.LayerStufe == "2.00000000000000") & (df_str.VType == "Actual")          #
)
# Filtering the data to Layer 3
df_layer3 = df_str.filter(
    (df_str.LayerStufe == "3.00000000000000") & (df_str.VType == "Actual")
)
# Filtering the data to Layer 4
df_layer4 = df_str.filter(
    (df_str.LayerStufe == "4.00000000000000") & (df_str.VType == "Actual")
)
# Filtering the data to Layer BU 
df_layerBU = df_str.filter(df_str.VType == "Budget")

#--- 2.3.2 Transformations on layer level

# In placeholder df_layer2 = df_layer2.withColumns({ })
# In placeholder df_layer4 = df_layer4.withColumns({ })


#-------------------------------------------------
# 3. Save Data
#-------------------------------------------------

# Save the gpr_PPR_layer2
df_layer2.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(
    f"{env}.cur.gpr_PPR_layer2"
)
# Save the gpr_PPR_layer3
df_layer3.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(
    f"{env}.cur.gpr_PPR_layer3"
)
# Save the gpr_PPR_layer4
df_layer4.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(
    f"{env}.cur.gpr_PPR_layer4"
)
### Save the gpr_PPR_layerBU
df_layerBU.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(
    f"{env}.cur.gpr_PPR_layerBU"
)