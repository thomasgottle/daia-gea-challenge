# Databricks notebook source
# RAW TO BRONZE

#-------------------------------------------------
# 0. Setup
#-------------------------------------------------

env = dbutils.widgets.get("Environments")

#-------------------------------------------------
# 1. Access Data
#-------------------------------------------------

df_raw = spark.read.parquet(f"/Volumes/{env}/raw/source_files/gpr/sql_ppr")

#-------------------------------------------------
# 2. Save Data
#-------------------------------------------------

df_raw.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(
    f"{env}.raw.gpr_PPR_raw"
)