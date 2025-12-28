# Databricks notebook source
# RAW TO BRONZE

#-------------------------------------------------
# 1. Access Data
#-------------------------------------------------

df_raw = spark.read.table("gp_perfman_int.raw.gpr_ppr_src")

#-------------------------------------------------
# 2. Save Data
#-------------------------------------------------

df_raw.write.mode("overwrite").option(
    "overwriteSchema", "true"
).saveAsTable("gp_perfman_int.raw.gpr_ppr_raw")