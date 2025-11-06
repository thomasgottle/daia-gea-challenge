# Databricks notebook source
# DBTITLE 1,Pandas NumPy PySpark and Matplotlib Import
#-------------------------------------------------
# 0. Setup
#-------------------------------------------------

import pandas as pd
import numpy as np
from pyspark.sql import functions as F
import matplotlib.pyplot as plt

# COMMAND ----------

# DBTITLE 1,Filter Raw Data
#-------------------------------------------------
# 1. Access Data
#-------------------------------------------------
# Tests on raw layer
dfraw = spark.read.parquet("/Volumes/gp_perfman_lab/raw/source_files/gpr/sql_ppr")

#-------------------------------------------------
# 2. Preprocessing & Transformation
#-------------------------------------------------
dfraw_filtered = dfraw.filter((dfraw["YYYY"] == 2025) & (dfraw["Plant"] == "Bakel"))
#display(dfraw.count())
display(dfraw_filtered)


# COMMAND ----------

# DBTITLE 1,Filter Structured Data
#-------------------------------------------------
# 1. Access Data
#-------------------------------------------------
# Test on structured layer
dfstr = spark.read.table("gp_perfman_lab.str.gpr_ppr_str")

#-------------------------------------------------
# 2. Preprocessing & Transformation
#-------------------------------------------------
dfstr_filtered = dfstr.filter((dfstr["YYYY"] == 2025) & (dfstr["Plant"] == "Bakel"))
#display(dfstr.count())
display(dfstr_filtered)

# COMMAND ----------

# DBTITLE 1,Filter Curated Data
#-------------------------------------------------
# 1. Access Data
#-------------------------------------------------
# Tests on cur layer

dfcur = spark.read.table("gp_perfman_lab.cur.gpr_ppr_layer4")

#-------------------------------------------------
# 2. Preprocessing & Transformation
#-------------------------------------------------
dfcur_filtered = dfcur.filter((F.col("YYYY") == 2025) & (F.col("Plant") == "Bakel") & (F.col("L4_Manufacturing") == "Assembly")) 
dfcur_sorted = dfcur_filtered.orderBy(
    ["YYYY", "Plant", "Period", "LayerStufe"],
    ascending=[True, True, True, True]
)

display(dfcur_sorted)

# --- Set the KPI column name here ---
KPI_COLUMN = "KFPOe_Time"

# Aggregate for KPI and round to 2 decimals
kpi_ts = (
    dfcur_sorted
      .groupBy("PeriodDate")
      .agg(F.round(F.sum(F.col(KPI_COLUMN).cast("double")), 2).alias(f"{KPI_COLUMN}_total"))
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


# COMMAND ----------

# DBTITLE 1,Filter Consumer Data
#-------------------------------------------------
# 1. Access Data
#-------------------------------------------------
# Test on consumer layer
# Read & filter
dfcon = spark.read.table("gp_perfman_lab.con.gpr_ppr_withcalculation")

#-------------------------------------------------
# 2. Preprocessing & Transformation
#-------------------------------------------------
dfcon_filtered = dfcon.filter((F.col("YYYY") == 2025) & (F.col("Plant") == "Bakel"))
dfcon_sorted = dfcon_filtered.orderBy(["YYYY", "Plant", "Period", "LayerStufe"], ascending=[True, True, True, True])

display(dfcon_sorted)
