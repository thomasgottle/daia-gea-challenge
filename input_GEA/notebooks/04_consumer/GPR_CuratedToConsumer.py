# Databricks notebook source
# GOLD TO CONSUMED: PREPARE FOR VISUALISATIONA ND ANALTICS

# -------------------------------------------------
# 0. Setup
# -------------------------------------------------

# Import libraries
from pyspark.sql import functions as F

# Get environment parameter
env = dbutils.widgets.get("Environments")

# -------------------------------------------------
# 1. Access Data
# -------------------------------------------------

df_layer4 = spark.table(f"{env}.cur.gpr_ppr_layer4")
df_layer3 = spark.table(f"{env}.cur.gpr_ppr_layer3")
df_layer2 = spark.table(f"{env}.cur.gpr_ppr_layer2")
df_layerbu = spark.table(f"{env}.cur.gpr_ppr_layerbu")
df_plantdetails = spark.table(f"{env}.cur.gpr_dim_plant")

# -------------------------------------------------
# 2. Preprocessing & Transformation
# -------------------------------------------------

# --- 2.1 Aggregations from Layer 4 to Layer 2 ---
# for direct and indirect
layer2_calcs = df_layer4.groupBy("Period", "Plant", "VType").agg(
    F.avg("HoursPerShift").alias("AvgHoursPerShift_L4"),
    F.sum("FTEs").alias("SumFTEs_L4"),
    F.max("Days").alias("MaxDays_L4"),
    F.sum("VacationHours").alias("SumVacationHours_L4"),
    F.sum("SickHours").alias("SumSickHours_L4"),
    F.sum("ShiftedHours").alias("SumShiftedHours_L4"),
    F.sum("OvertimeHours").alias("SumOvertimeHours_L4"),
    F.sum("ContingentHours").alias("SumContingentHours_L4"),
    F.sum("BookedHours").alias("SumBookedHours_L4"),
    F.sum("PrePlannedHours").alias("SumPrePlannedHours_L4"),
    F.sum("MaximizedHours").alias("SumMaximizedHours_L4"),
    F.sum("OutsourcedHours").alias("SumOutsourcedHours_L4"),
    F.sum("CostCenterCost").alias("SumCostCenterCost_L4"),
    F.sum("PersonnelCost").alias("SumPersonnelCost_L4"),
    F.sum("DepreciationCost").alias("SumDepreciationCost_L4"),
    F.sum("EnergyCost").alias("SumEnergyCost_L4"),
    F.sum("ContingentCost").alias("SumContingentCost_L4"),
    F.sum("OutsourcingCost").alias("SumOutsourcingCost_L4"),
    F.sum("SuppliesCost").alias("SumSuppliesCost_L4"),
    F.sum("RepairCost").alias("SumRepairCost_L4"),
    F.sum("RentalAndLandCost").alias("SumRentalAndLandCost_L4"),
    F.sum("CostAbsorption").alias("SumCostAbsorption_L4"),
    F.sum("CostAbsorption2").alias("SumCostAbsorption2_L4"),
    F.sum("PrePlannedHours+1").alias("SumPrePlannedHoursPlusOne_L4"),
    F.sum("PrePlannedHours+2").alias("SumPrePlannedHoursPlusTwo_L4"),
    F.sum("PrePlannedHours+3").alias("SumPrePlannedHoursPlusThree_L4"),
    F.sum("PrePlannedHours+4").alias("SumPrePlannedHoursPlusFour_L4"),
    F.sum("PrePlannedHours+5").alias("SumPrePlannedHoursPlusFive_L4"),
    F.sum("PrePlannedHours+6").alias("SumPrePlannedHoursPlusSix_L4"),
    F.sum("TheoreticalAttendance").alias("SumTheoreticalAttendance_L4"),
    F.sum("NormalAttendance").alias("SumNormalAttendance_L4"),
    F.sum("OwnAttendance").alias("SumOwnAttendance_L4"),
    F.sum("Attendance").alias("SumAttendance_L4"),
    F.sum("FlexibilityHours").alias("SumFlexibilityHours_L4"),
    F.sum("Temps").alias("SumTemps_L4"),
    F.sum("PlannedHours+1").alias("SumPlannedHoursPlusOne_L4"),
    F.sum("PlannedHours+2").alias("SumPlannedHoursPlusTwo_L4"),
    F.sum("PlannedHours+3").alias("SumPlannedHoursPlusThree_L4"),
    F.sum("PlannedHours+4").alias("SumPlannedHoursPlusFour_L4"),
    F.sum("PlannedHours+5").alias("SumPlannedHoursPlusFive_L4"),
    F.sum("PlannedHours+6").alias("SumPlannedHoursPlusSix_L4"),
)
# for direct layer only
layer2_direct = (
    df_layer4.filter(F.col("DirInd") == "Dir")  # only direct rows
    .groupBy("Period", "Plant", "VType")
    .agg(F.sum("Attendance").alias("SumDirectAttendance_L4"))
)

# --- 2.2 Aggregations from Layer BU to Layer 2 ---
layer2_budget = (
    df_layerbu
    .groupBy("YYYY", "Plant")
    .agg(F.sum("BookedHours").alias("SumBudgetHours_L4"))
)

# --- 2.3 Join calculations back to Layer 2
df_layer2_enriched = (
    df_layer2
    .join(df_plantdetails, on=["L2ID"], how="left")
    .join(layer2_calcs, on=["Period", "Plant", "VType"], how="left")
    .join(layer2_direct, on=["Period", "Plant", "VType"], how="left")
    .join(layer2_budget, on=["YYYY", "Plant"], how="left")
)

# Define mapping
replacements = {
    "HoursPerShift": "AvgHoursPerShift_L4",
    "FTEs": "SumFTEs_L4",
    "Days": "MaxDays_L4",
    "VacationHours": "SumVacationHours_L4",
    "SickHours": "SumSickHours_L4",
    "ShiftedHours": "SumShiftedHours_L4",
    "OvertimeHours": "SumOvertimeHours_L4",
    "ContingentHours": "SumContingentHours_L4",
    "BookedHours": "SumBookedHours_L4",
    "PrePlannedHours": "SumPrePlannedHours_L4",
    "BudgetHours": "SumBudgetHours_L4",
    "MaximizedHours": "SumMaximizedHours_L4",
    "OutsourcedHours": "SumOutsourcedHours_L4",
    "CostCenterCost": "SumCostCenterCost_L4",
    "PersonnelCost": "SumPersonnelCost_L4",
    "DepreciationCost": "SumDepreciationCost_L4",
    "EnergyCost": "SumEnergyCost_L4",
    "ContingentCost": "SumContingentCost_L4",
    "OutsourcingCost": "SumOutsourcingCost_L4",
    "SuppliesCost": "SumSuppliesCost_L4",
    "RepairCost": "SumRepairCost_L4",
    "RentalAndLandCost": "SumRentalAndLandCost_L4",
    "CostAbsorption": "SumCostAbsorption_L4",
    "CostAbsorption2": "SumCostAbsorption2_L4",
    "PrePlannedHours+1": "SumPrePlannedHoursPlusOne_L4",
    "PrePlannedHours+2": "SumPrePlannedHoursPlusTwo_L4",
    "PrePlannedHours+3": "SumPrePlannedHoursPlusThree_L4",
    "PrePlannedHours+4": "SumPrePlannedHoursPlusFour_L4",
    "PrePlannedHours+5": "SumPrePlannedHoursPlusFive_L4",
    "PrePlannedHours+6": "SumPrePlannedHoursPlusSix_L4",
    "TheoreticalAttendance": "SumTheoreticalAttendance_L4",
    "NormalAttendance": "SumNormalAttendance_L4",
    "OwnAttendance": "SumOwnAttendance_L4",
    "Attendance": "SumAttendance_L4",
    "DirectAttendance": "SumDirectAttendance_L4",
    "FlexibilityHours": "SumFlexibilityHours_L4",
    "Temps": "SumTemps_L4",
    "PlannedHours+1": "SumPlannedHoursPlusOne_L4",
    "PlannedHours+2": "SumPlannedHoursPlusTwo_L4",
    "PlannedHours+3": "SumPlannedHoursPlusThree_L4",
    "PlannedHours+4": "SumPlannedHoursPlusFour_L4",
    "PlannedHours+5": "SumPlannedHoursPlusFive_L4",
    "PlannedHours+6": "SumPlannedHoursPlusSix_L4",
}

# Apply replacements
for target_col, source_col in replacements.items():
    df_layer2_enriched = df_layer2_enriched.withColumn(
        target_col, F.col(source_col)
    ).drop(  # overwrite L2 column
        source_col
    )  # drop helper column


# --- 2.4 Calculations made on Layer 2 ---
def safe_div(num, denom):
    return F.when(denom != 0, num / denom).otherwise(F.lit(None))


# KPI Formulas
kpi_formulas = {
    "Efficiency": safe_div(
        F.col("BookedHours"),
        F.col("Attendance")
    ),
    "DirectEfficiency": safe_div(
        F.col("BookedHours"),
        F.col("DirectAttendance")
    ),
    "HourlyRateApplied": safe_div(
        F.col("CostAbsorption"),
        F.col("BookedHours")
    ),
    "FlexibilityPercent": safe_div(
        F.col("ShiftedHours") + F.col("OvertimeHours") + F.col("ContingentHours") + F.col("OutsourcedHours"),
        F.col("Attendance") + F.col("OutsourcedHours")
    ),
    "SickPercent": safe_div(
        F.col("SickHours"),
        F.col("TheoreticalAttendance")
    ),
    "BookedPlannedRatio": safe_div(
        F.col("BookedHours"),
        F.col("PrePlannedHours")
    ),
    "UtilizationBudgetedRatio": safe_div(
        F.col("BookedHours"),
        F.col("BudgetHours")
    ),
    "UtilizationMaximizedRatio": safe_div(
        F.col("BookedHours"),
        F.col("MaximizedHours")
    ),
    "HourlyRateCalculated": safe_div(
        F.col("CostCenterCost"),
        F.col("BookedHours")
    ),
    "OtherCost":
        F.col("CostCenterCost")
        - (
            F.col("PersonnelCost")
            + F.col("DepreciationCost")
            + F.col("EnergyCost")
            + F.col("ContingentCost")
            + F.col("OutsourcingCost")
            + F.col("SuppliesCost")
            + F.col("RepairCost")
            + F.col("RentalAndLandCost")
        )
}

# Apply all KPI calculations
for kpi, formula in kpi_formulas.items():
    df_layer2_enriched = df_layer2_enriched.withColumn(kpi, formula)

# -------------------------------------------------
# 3. Save Data
# -------------------------------------------------

(
    df_layer2_enriched.write.format("delta")
    .mode("overwrite")
    .option("overwriteSchema", "true")
    .saveAsTable(f"{env}.con.gpr_ppr_plant_enriched")
)

# COMMAND ----------

# -------------------------------------------------
# 1. Access Data
# -------------------------------------------------

df_layer2_enriched = spark.table(f"{env}.con.gpr_ppr_plant_enriched")

# -------------------------------------------------
# 2. Preprocessing & Transformation
# -------------------------------------------------

# --- 2.1 Aggregations from Layer 2 to Region ---

# for direct and indirect
df_division_enriched = df_layer2_enriched.groupBy("Period", "Division", "VType").agg(
    F.avg("HoursPerShift").alias("HoursPerShift"),
    F.sum("VacationHours").alias("VacationHours"),
    F.sum("SickHours").alias("SickHours"),
    F.sum("ShiftedHours").alias("ShiftedHours"),
    F.sum("OvertimeHours").alias("OvertimeHours"),
    F.sum("ContingentHours").alias("ContingentHours"),
    F.sum("BookedHours").alias("BookedHours"),
    F.sum("BudgetHours").alias("BudgetHours"),
    F.sum("PrePlannedHours").alias("PrePlannedHours"),
    F.sum("MaximizedHours").alias("MaximizedHours"),
    F.sum("OutsourcedHours").alias("OutsourcedHours"),
    F.sum("CostCenterCost").alias("CostCenterCost"),
    F.sum("PersonnelCost").alias("PersonnelCost"),
    F.sum("DepreciationCost").alias("DepreciationCost"),
    F.sum("EnergyCost").alias("EnergyCost"),
    F.sum("ContingentCost").alias("ContingentCost"),
    F.sum("OutsourcingCost").alias("OutsourcingCost"),
    F.sum("SuppliesCost").alias("SuppliesCost"),
    F.sum("RepairCost").alias("RepairCost"),
    F.sum("RentalAndLandCost").alias("RentalAndLandCost"),
    F.sum("CostAbsorption").alias("CostAbsorption"),
    F.sum("CostAbsorption2").alias("CostAbsorption2"),
    F.sum("PrePlannedHours+1").alias("PrePlannedHours+1"),
    F.sum("PrePlannedHours+2").alias("PrePlannedHours+2"),
    F.sum("PrePlannedHours+3").alias("PrePlannedHours+3"),
    F.sum("PrePlannedHours+4").alias("PrePlannedHours+4"),
    F.sum("PrePlannedHours+5").alias("PrePlannedHours+5"),
    F.sum("PrePlannedHours+6").alias("PrePlannedHours+6"),
    F.sum("TheoreticalAttendance").alias("TheoreticalAttendance"),
    F.sum("NormalAttendance").alias("NormalAttendance"),
    F.sum("OwnAttendance").alias("OwnAttendance"),
    F.sum("Attendance").alias("Attendance"),
    F.sum("DirectAttendance").alias("DirectAttendance"),
    F.sum("FlexibilityHours").alias("FlexibilityHours"),
    F.sum("Temps").alias("Temps"),
    F.sum("PlannedHours+1").alias("PlannedHours+1"),
    F.sum("PlannedHours+2").alias("PlannedHours+2"),
    F.sum("PlannedHours+3").alias("PlannedHours+3"),
    F.sum("PlannedHours+4").alias("PlannedHours+4"),
    F.sum("PlannedHours+5").alias("PlannedHours+5"),
    F.sum("PlannedHours+6").alias("PlannedHours+6")
)

# --- 2.4 Calculations made on Region level ---
def safe_div(num, denom):
    return F.when(denom != 0, num / denom).otherwise(F.lit(None))


# KPI Formulas
kpi_formulas = {
    "Efficiency": safe_div(
        F.col("BookedHours"),
        F.col("Attendance")
    ),
    "DirectEfficiency": safe_div(
        F.col("BookedHours"),
        F.col("DirectAttendance")
    ),
    "HourlyRateApplied": safe_div(
        F.col("CostAbsorption"),
        F.col("BookedHours")
    ),
    "FlexibilityPercent": safe_div(
        F.col("ShiftedHours") + F.col("OvertimeHours") + F.col("ContingentHours") + F.col("OutsourcedHours"),
        F.col("Attendance") + F.col("OutsourcedHours")
    ),
    "SickPercent": safe_div(
        F.col("SickHours"),
        F.col("TheoreticalAttendance")
    ),
    "BookedPlannedRatio": safe_div(
        F.col("BookedHours"),
        F.col("PrePlannedHours")
    ),
    "UtilizationBudgetedRatio": safe_div(
        F.col("BookedHours"),
        F.col("BudgetHours")
    ),
    "UtilizationMaximizedRatio": safe_div(
        F.col("BookedHours"),
        F.col("MaximizedHours")
    ),
    "HourlyRateCalculated": safe_div(
        F.col("CostCenterCost"),
        F.col("BookedHours")
    ),
    "OtherCost":
        F.col("CostCenterCost")
        - (
            F.col("PersonnelCost")
            + F.col("DepreciationCost")
            + F.col("EnergyCost")
            + F.col("ContingentCost")
            + F.col("OutsourcingCost")
            + F.col("SuppliesCost")
            + F.col("RepairCost")
            + F.col("RentalAndLandCost")
        )
}

# Apply all KPI calculations
for kpi, formula in kpi_formulas.items():
    df_division_enriched = df_division_enriched.withColumn(kpi, formula)


# -------------------------------------------------
# 3. Save Data
# -------------------------------------------------

(
    df_division_enriched.write.format("delta")
    .mode("overwrite")
    .option("overwriteSchema", "true")
    .saveAsTable(f"{env}.con.gpr_ppr_division_enriched")
)

# COMMAND ----------

import matplotlib.pyplot as plt

KPI_COLUMN = dbutils.widgets.get("KPI")
df_layer2_enriched = spark.table(f"{env}.con.gpr_ppr_plant_enriched")

# Show result
# Aggregate KPI at the Spark level before converting
kpi_ts = (
    df_layer2_enriched
    .filter(F.col("Plant") == "Bakel")
    .groupBy("PeriodDate")
    .agg(F.sum(KPI_COLUMN).alias(f"{KPI_COLUMN}_total"))
    .orderBy("PeriodDate")
)

# Convert to Pandas & ensure rounded in Pandas too
pdf = (
    kpi_ts.toPandas()
          .dropna(subset=["PeriodDate", f"{KPI_COLUMN}_total"])
          .sort_values("PeriodDate")
)
pdf[f"{KPI_COLUMN}_total"] = pdf[f"{KPI_COLUMN}_total"].round(2)

# Plot
plt.figure(figsize=(12, 4))
plt.plot(pdf["PeriodDate"], pdf[f"{KPI_COLUMN}_total"], marker="o")

# Add rounded data labels on each point
for x, y in zip(pdf["PeriodDate"], pdf[f"{KPI_COLUMN}_total"]):
    plt.text(x, y, f"{y:,.2f}", ha="center", va="bottom", fontsize=8)

plt.title(f"Sum of {KPI_COLUMN} by Period")
plt.xlabel("PeriodDate")
plt.ylabel(f"{KPI_COLUMN} (sum)")
plt.tight_layout()