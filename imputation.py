# Databricks notebook source
# MAGIC %md
# MAGIC

# COMMAND ----------

# MAGIC %md
# MAGIC ### BookedHours

# COMMAND ----------

# MAGIC %md
# MAGIC

# COMMAND ----------

import pyspark.sql.functions as F

# 1. Daten laden (Ihre saubere Tabelle)
df_clean = spark.read.table("gp_perfman_int.cur.workforce_kpi_clean_group12")

# 2. Die "Logische Lücke" definieren
# Bedingung: (Keine Stunden) UND (Aber Ressourcen vorhanden)
gap_condition = (
    (F.col("BookedHours").isNull() | (F.col("BookedHours") == 0)) & 
    (
        (F.col("FullTimeEquivalents") > 0) | 
        (F.col("TemporaryWorkers") > 0) | 
        (F.col("OutsourcedHours") > 0)
    )
)

# 3. Filtern und Zählen
missing_work_df = df_clean.filter(gap_condition)
total_gaps = missing_work_df.count()
total_rows = df_clean.count()

print(f"--- ANALYSE DER FEHLENDEN STUNDEN ---")
print(f"Gesamtanzahl Zeilen: {total_rows}")
print(f"Zeilen mit Ressourcen aber OHNE BookedHours: {total_gaps}")
print(f"Anteil an Daten: {(total_gaps/total_rows)*100:.2f}%")

# 4. Wer sind die Haupt-Verursacher? (Welche Werke haben dieses Problem am öftesten?)
print("\nTop 10 Werke mit fehlenden Stunden (trotz vorhandener Mitarbeiter):")
missing_work_df.groupBy("PlantName") \
    .count() \
    .orderBy(F.col("count").desc()) \
    .show(10)

# 5. Beispiel-Daten zeigen (damit wir sehen, was wir füllen müssen)
print("\nBeispiel-Daten (Input für unseren Algorithmus):")
missing_work_df.select(
    "PlantName", "PeriodDate", "BookedHours", 
    "FullTimeEquivalents", "TemporaryWorkers", "OutsourcedHours"
).show(5)

# COMMAND ----------

import pyspark.sql.functions as F

# 1. Define "Headcount" (People who need to be converted to hours)
#    Note: We do NOT add OutsourcedHours here, because they are not people.
df_calc = df_clean .withColumn(
    "TotalStaff_Heads", 
    F.coalesce(F.col("FullTimeEquivalents"), F.lit(0)) + 
    F.coalesce(F.col("TemporaryWorkers"), F.lit(0))
)

# 2. Define "Already Known Hours" (External work that is already in hours)
df_calc = df_calc.withColumn(
    "External_Hours_Sum",
    F.coalesce(F.col("OutsourcedHours"), F.lit(0)) + 
    F.coalesce(F.col("HiredPersonnelHours"), F.lit(0))
)

# ---------------------------------------------------------
# STEP A: Learn Factor (Internal Productivity only)
# ---------------------------------------------------------
# We want to know: How many hours does ONE internal person generate?
# Formula: (BookedHours - ExternalHours) / InternalStaff
# This isolates the productivity of the FTEs.
valid_data = df_calc.filter(
    (F.col("BookedHours") > 0) & 
    (F.col("TotalStaff_Heads") > 0)
)

plant_factors = valid_data.groupBy("PlantName").agg(
    # We subtract external hours to get pure "Internal Hours"
    ((F.sum("BookedHours") - F.sum("External_Hours_Sum")) / F.sum("TotalStaff_Heads")).alias("AvgHoursPerHead")
)

# ---------------------------------------------------------
# STEP B: Apply Logic (Heads * Factor + External Hours)
# ---------------------------------------------------------
df_imputed = df_calc.join(plant_factors, on="PlantName", how="left")

df_imputed = df_imputed.withColumn(
    "BookedHours_Imputed",
    F.when(
        (F.col("BookedHours").isNull() | (F.col("BookedHours") == 0)), 
        
        # THE CORRECT FORMULA:
        # (Internal Heads * Factor) + (Already Known External Hours)
        F.round(
            (F.col("TotalStaff_Heads") * F.col("AvgHoursPerHead")) + F.col("External_Hours_Sum"), 
            2
        )
    ).otherwise(F.col("BookedHours"))
)

# ---------------------------------------------------------
# CHECK
# ---------------------------------------------------------
print("Updated Algorithm (Including Outsourced Hours) applied.")
df_imputed.filter(F.col("BookedHours").isNull() & (F.col("External_Hours_Sum") > 0)) \
    .select("PlantName", "BookedHours_Imputed", "TotalStaff_Heads", "External_Hours_Sum") \
    .show(5)

# COMMAND ----------



# COMMAND ----------

# MAGIC %md
# MAGIC %md
# MAGIC This is the documentation for the "Hybrid Workforce Reconstruction Algorithm".This algorithm is much smarter than a simple average because it understands the difference between People (Heads) and Time (Hours). It prevents the mathematical error of adding "5 people + 200 hours = 205".Here is the breakdown of the logic for your documentation:1. The Core Logic (The Formula)The algorithm reconstructs missing BookedHours based on the resources present in that specific month using this formula:$$\text{Estimated Hours} = (\underbrace{\text{Total Heads} \times \text{Plant Productivity Factor}}_{\text{Internal Work}}) + \underbrace{\text{External Hours}}_{\text{External Work}}$$2. Step-by-Step LogicStep 1: Unit SeparationIt splits your inputs into two groups to avoid unit errors:Heads (People): FullTimeEquivalents + TemporaryWorkers. These need to be multiplied by a factor to become hours.Hours (Time): OutsourcedHours + HiredPersonnelHours. These are already hours and are just added at the end.Step 2: Learning the Factor (Training)It looks at valid months (where data exists) to learn how hard a plant works.Logic: It subtracts the known External Hours from the Total Booked Hours to isolate Internal Productivity.Result: It calculates a specific AvgHoursPerHead for every single plant (e.g., Suzhou might be 180, Bangalore might be 160).Step 3: Reconstruction (Imputation)For rows where BookedHours is NULL, it rebuilds the number:Take the Heads (e.g., 55.8).Multiply by the Learned Factor.Add the External Hours (e.g., 2393).

# COMMAND ----------

import pyspark.sql.functions as F

# 1. Load RAW with RecordID
df_raw = spark.read.table("gp_perfman_int.cur.gpr_ppr_cur_layer4__group_12") \
              .select("RecordID", "PlantName", "PeriodDate", F.col("BookedHours").alias("Hours_RAW"))

# 2. Load NEW with RecordID
# We need to ensure RecordID was preserved through your pipeline (it usually is)
df_memory = df_imputed.select("RecordID", F.col("BookedHours_Imputed").alias("Hours_FINAL"))

# 3. Secure Join on RecordID (1-to-1 relationship)
df_compare = df_raw.join(df_memory, on="RecordID", how="inner")

# 4. Calculate Difference
df_compare = df_compare.withColumn(
    "Difference", 
    F.round(F.coalesce(F.col("Hours_FINAL"), F.lit(0)) - F.coalesce(F.col("Hours_RAW"), F.lit(0)), 2)
)

# 5. Classify (Improved Logic)
df_compare = df_compare.withColumn(
    "Change_Type",
    F.when(F.col("Hours_RAW").isNull() & F.col("Hours_FINAL").isNotNull(), "✅ Imputed (Was NULL)")
     .when((F.col("Hours_RAW") == 0) & (F.col("Hours_FINAL") > 0),         "✅ Imputed (Was Zero)") # The 0 -> Value case
     .when((F.col("Hours_RAW") < 0) & (F.col("Hours_FINAL") == 0),         "✅ Cleaned (Was Negative)")
     .when((F.col("Hours_RAW") > 0) & (F.abs(F.col("Difference")) > 1),    "⚠️ Changed Real Value") # Real data changed?
     .otherwise("No Change")
)

# ---------------------------------------------------------
# NEW REPORT
# ---------------------------------------------------------
print("--- PRECISE SAFETY CHECK (By RecordID) ---")
df_compare.groupBy("Change_Type").count().show(truncate=False)

print("\nDeep Dive: What are the 'Changed Real Values'? (If any):")
df_compare.filter(F.col("Change_Type") == "⚠️ Changed Real Value") \
    .select("PlantName", "PeriodDate", "Hours_RAW", "Hours_FINAL", "Difference") \
    .show(5)

# COMMAND ----------

import pyspark.sql.functions as F
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

# ---------------------------------------------------------
# 1. PREPARE DATA
# ---------------------------------------------------------

def get_missing_stats(df, col_name, status_label):
    # Check if PlantName exists before grouping
    if "PlantName" not in df.columns:
        print(f"Error: PlantName missing in dataframe for {status_label}")
        return None
        
    return df.groupBy("PlantName").agg(
        (
            F.sum(F.when(F.col(col_name).isNull() | (F.col(col_name) == 0), 1).otherwise(0)) 
            / F.count("*") * 100
        ).alias(status_label)
    )

# A. Calculate "Before" (Raw Data)
# We ensure we select PlantName this time
df_raw_for_plot = spark.read.table("gp_perfman_int.cur.gpr_ppr_cur_layer4__group_12") \
                       .filter(F.col("PlantStatus") == "active") \
                       .select("PlantName", F.col("BookedHours").alias("Hours_RAW"))

stats_before = get_missing_stats(df_raw_for_plot, "Hours_RAW", "Missing_Before (%)")

# B. Calculate "After" (Cleaned Data)
# We use 'df_imputed' and the 'BookedHours_Imputed' column
stats_after = get_missing_stats(df_imputed, "BookedHours_Imputed", "Missing_After (%)")

# ---------------------------------------------------------
# 2. GENERATE PLOT
# ---------------------------------------------------------
# Join and sort by highest missing percentage first
plot_data = stats_before.join(stats_after, on="PlantName", how="inner") \
                        .orderBy(F.col("Missing_Before (%)").desc()) \
                        .toPandas() \
                        .set_index("PlantName")

# Set plot size dynamically based on the number of plants
plt.figure(figsize=(10, 0.6 * len(plot_data)))

sns.heatmap(
    plot_data, 
    annot=True, 
    fmt=".1f", 
    # CHANGE IS HERE: Using the Yellow-Green-Blue color map
    cmap="YlGnBu", 
    vmin=0, vmax=100,
    linewidths=1,
    cbar_kws={'label': '% Missing or Zero Data'}
)

plt.title("Impact Analysis: Data Completeness (Before vs. After)", fontsize=14, pad=20)
plt.xlabel("Data Stage", fontsize=12)
plt.ylabel("Plant Name", fontsize=12)

# Optional: Save the plot for your paper
# plt.savefig("/dbfs/FileStore/tables/imputation_impact_plot.png", dpi=300, bbox_inches='tight')

plt.show()