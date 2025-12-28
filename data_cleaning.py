# Databricks notebook source
import pyspark.sql.functions as F
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

df_l4 = spark.read.table(
    "gp_perfman_int.cur.gpr_ppr_cur_layer4__group_12"
)

# Filter to ACTIVE plants only

df_l4_active = df_l4.filter(F.col("PlantStatus") == "active")

# COMMAND ----------

display(df_l4_active)

# COMMAND ----------

import pyspark.sql.functions as F
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

# ---------------------------------------------------------
# ÄNDERN SIE HIER DEN NAMEN DES KPIS, DEN SIE PRÜFEN WOLLEN
# Optionen: "VacationHours", "SickLeaveHours", "OvertimeHours", "ShiftedHours", "PreviousPlanHours"
kpi_to_analyze = "VacationHours" 
# ---------------------------------------------------------

print(f"--- ANALYSE FÜR: {kpi_to_analyze} ---")

# 1. Statistik der negativen Werte
total_count = df_l4_active.count()
neg_df = df_l4_active.filter(F.col(kpi_to_analyze) < 0)
neg_count = neg_df.count()
neg_share = (neg_count / total_count) * 100

print(f"Anzahl negativer Werte: {neg_count} von {total_count} ({neg_share:.2f}%)")

if neg_count > 0:
    # 2. Wir schauen uns 5 konkrete Beispiele an, wo der Wert negativ ist
    # Wir zeigen auch "PlantName" und "PeriodDate", um zu sehen, ob es ein Muster gibt
    print("\nBEISPIEL-DATENSÄTZE (Negative Werte):")
    neg_df.select("PlantName", "PeriodDate", kpi_to_analyze, "Attendance").show(5, truncate=False)

    # 3. Histogramm (Verteilung)
    # Wir konvertieren zu Pandas für das Plotting (nur die relevante Spalte)
    # Achtung: Wir nehmen eine Stichprobe, falls die Daten riesig sind, um Speicher zu sparen
    pdf_sample = df_l4_active.select(kpi_to_analyze).sample(fraction=0.5, seed=42).toPandas()
    
    plt.figure(figsize=(10, 5))
    sns.histplot(pdf_sample[kpi_to_analyze], bins=50, kde=False, color="red")
    plt.title(f"Verteilung von {kpi_to_analyze} (Achten Sie auf Werte < 0)", fontsize=14)
    plt.xlabel("Stunden")
    plt.ylabel("Anzahl")
    plt.axvline(0, color='black', linestyle='--') # Nulllinie
    plt.show()
else:
    print("Dieser KPI hat keine negativen Werte. Alles sauber!")

# COMMAND ----------

from pyspark.sql import functions as F
from pyspark.sql.types import DoubleType
df_l4 = spark.read.table(
    "gp_perfman_int.cur.gpr_ppr_cur_layer4__group_12"
)

# Filter to ACTIVE plants only

df_l4_active = df_l4.filter(F.col("PlantStatus") == "active")
# 1. Ihre vollständige KPI-Liste (inklusive Kosten)
all_kpis = [
    "BookedHours", "FullTimeEquivalents",  "TheoreticalAttendance",
    "NormalAttendance", "OwnAttendance",  "SickLeaveHours","VacationHours","OvertimeHours", "ShiftedHours", "HiredPersonnelHours", "TemporaryWorkers","WorkingDays", "BudgetedHours", "OutsourcedHours",

 "CostCenterCost","PersonnelCost" ,"DepreciationCost", "EnergyCost" ,"ContingentWorkforceCost","ContingentWorkforce","OutsourcedServices"
   , "FlexibleHours"
    
   ,"UnitsProduced" ,

  "Attendance","Efficiency","FlexibilityPercentage","SickPercentage"
   

]



print(f"{'KPI Name':<30} | {'Type':<10} | {'TxtNull':<7} | {'Negativ':<7} | {'Min':<12} | {'Max':<12} | {'Avg':<12}")
print("-" * 115)

# Wir iterieren durch jeden KPI
for col_name in all_kpis:
    if col_name in df_l4_active.columns:
        # A. Aktueller Datentyp
        current_type = dict(df_l4_active.dtypes)[col_name]
        
        # B. Check auf das Wort "null" (Text-Problem)
        text_null_count = df_l4_active.filter(F.col(col_name).cast("string") == "null").count()
        
        # C. Um Min/Max/Avg zu berechnen, zwingen wir Spark temporär, es als Zahl zu lesen
        # (Selbst wenn es aktuell String ist, wollen wir wissen, welche Zahl drin steckt)
        df_temp = df_l4_active.withColumn("temp_val", F.col(col_name).cast(DoubleType()))
        
        stats = df_temp.select(
            F.min("temp_val").alias("min_v"),
            F.max("temp_val").alias("max_v"),
            F.avg("temp_val").alias("avg_v"),
            F.sum(F.when(F.col("temp_val") < 0, 1).otherwise(0)).alias("neg_count")
        ).collect()[0]
        
        # Formatierung für die Ausgabe
        min_s = f"{stats['min_v']:.2f}" if stats['min_v'] is not None else "None"
        max_s = f"{stats['max_v']:.2f}" if stats['max_v'] is not None else "None"
        avg_s = f"{stats['avg_v']:.2f}" if stats['avg_v'] is not None else "None"
        
        print(f"{col_name:<30} | {current_type:<10} | {text_null_count:<7} | {stats['neg_count']:<7} | {min_s:<12} | {max_s:<12} | {avg_s:<12}")
        
    else:
        print(f"{col_name:<30} | NICHT GEFUNDEN IN DATENBANK")

# COMMAND ----------

from pyspark.sql import functions as F
from pyspark.sql.types import DoubleType

# 1. Daten laden (falls nicht schon geladen)
# df_l4_active = ... (Ihr bestehender DataFrame)

# 2. Ihre KPI Liste
all_kpis = [
    "BookedHours", "FullTimeEquivalents", "TheoreticalAttendance",
    "NormalAttendance", "OwnAttendance", "SickLeaveHours", "VacationHours",
    "OvertimeHours", "ShiftedHours", "HiredPersonnelHours", "TemporaryWorkers",
    "WorkingDays", "BudgetedHours", "OutsourcedHours", "CostCenterCost",
    "PersonnelCost", "DepreciationCost", "EnergyCost", "ContingentWorkforceCost",
    "ContingentWorkforce", "OutsourcedServices", "FlexibleHours",
    "UnitsProduced", "Attendance", "Efficiency", "FlexibilityPercentage", "SickPercentage"
]

# 3. Header für die Tabelle (angepasst an Ihre Wunsch-Reihenfolge)
# Wir nutzen etwas breitere Spalten (z.B. <12), damit große Zahlen reinpassen
print(f"{'KPI Name':<25} | {'Mean (Ø)':<12} | {'StdDev':<12} | {'Min':<12} | {'25% (Q1)':<10} | {'50% (Med)':<10} | {'75% (Q3)':<10} | {'Max':<12}")
print("-" * 130)

# 4. Loop durch die Spalten
for col_name in all_kpis:
    if col_name in df_l4_active.columns:
        # A. Vorbereitung: "null"-Text zu echtem NULL und Cast zu Double
        df_calc = df_l4_active.withColumn(
            col_name, 
            F.when(F.col(col_name).cast("string") == "null", None)
             .otherwise(F.col(col_name).cast(DoubleType()))
        )
        
        # B. Statistik-Block (Alles in einem Rutsch für Performance!)
        # Wir holen Mean, Std, Min, Max gleichzeitig
        stats_row = df_calc.select(
            F.mean(col_name).alias("mean"),
            F.stddev(col_name).alias("std"),
            F.min(col_name).alias("min"),
            F.max(col_name).alias("max")
        ).collect()[0]
        
        # C. Quartile berechnen (separater Schritt nötig für approxQuantile)
        # 0.01 ist die Fehlertoleranz (für Speed). 0.0 wäre exakt, aber langsamer.
        quantiles = df_calc.stat.approxQuantile(col_name, [0.25, 0.50, 0.75], 0.01)
        
        # D. Werte zuweisen und "None" (leere Daten) abfangen
        val_mean = stats_row["mean"]
        val_std  = stats_row["std"]
        val_min  = stats_row["min"]
        val_max  = stats_row["max"]
        val_25   = quantiles[0]
        val_50   = quantiles[1]
        val_75   = quantiles[2]

        # E. Formatierung (2 Nachkommastellen oder "Nan" wenn leer)
        def fmt(x): return f"{x:.2f}" if x is not None else "Nan"

        print(f"{col_name:<25} | {fmt(val_mean):<12} | {fmt(val_std):<12} | {fmt(val_min):<12} | {fmt(val_25):<10} | {fmt(val_50):<10} | {fmt(val_75):<10} | {fmt(val_max):<12}")

    else:
        print(f"{col_name:<25} | NICHT GEFUNDEN")

# COMMAND ----------

# MAGIC %md
# MAGIC Was wir tun werden (Die Logik)
# MAGIC Q1 (25%) und Q3 (75%) berechnen: Wo liegen die mittleren 50% Ihrer Daten?
# MAGIC
# MAGIC IQR berechnen: Der Abstand zwischen Q1 und Q3.
# MAGIC
# MAGIC Grenzen setzen:
# MAGIC
# MAGIC Alles über Q3 + 1.5 * IQR ist ein Ausreißer nach oben (zu hoch).
# MAGIC
# MAGIC Alles unter Q1 - 1.5 * IQR ist ein Ausreißer nach unten (zu niedrig).

# COMMAND ----------

from pyspark.sql import functions as F
from pyspark.sql.types import DoubleType

# 1. Daten laden und filtern
df_l4 = spark.read.table("gp_perfman_int.cur.gpr_ppr_cur_layer4__group_12")
df_l4_active = df_l4.filter(F.col("PlantStatus") == "active")

# 2. Ihre KPI Liste
all_kpis = [
    "BookedHours", "FullTimeEquivalents", "TheoreticalAttendance",
    "NormalAttendance", "OwnAttendance", "SickLeaveHours", "VacationHours",
    "OvertimeHours", "ShiftedHours", "HiredPersonnelHours", "TemporaryWorkers",
    "WorkingDays", "BudgetedHours", "OutsourcedHours", "CostCenterCost",
    "PersonnelCost", "DepreciationCost", "EnergyCost", "ContingentWorkforceCost",
    "ContingentWorkforce", "OutsourcedServices", "FlexibleHours",
    "UnitsProduced", "Attendance", "Efficiency", "FlexibilityPercentage", "SickPercentage"
]

# 3. WICHTIG: Erstmal Datentypen reparieren (Pre-Cleaning)
# Damit approxQuantile nicht abstürzt, müssen wir sicherstellen, dass alles Double ist
df_calc = df_l4_active
for kpi in all_kpis:
    if kpi in df_calc.columns:
        # Text "null" zu echtem None & Cast zu Double
        df_calc = df_calc.withColumn(
            kpi, 
            F.when(F.col(kpi).cast("string") == "null", None)
             .otherwise(F.col(kpi).cast(DoubleType()))
        )

# 4. Die IQR Analyse
print(f"{'KPI Name':<25} | {'Q1 (25%)':<10} | {'Q3 (75%)':<10} | {'Lower Limit':<12} | {'Upper Limit':<12} | {'Outliers':<8}")
print("-" * 95)

for col_name in all_kpis:
    if col_name in df_calc.columns:
        # A. Wir berechnen die Quantile (Genauigkeit 0.05 reicht für Performance)
        quantiles = df_calc.stat.approxQuantile(col_name, [0.25, 0.75], 0.05)
        q1 = quantiles[0]
        q3 = quantiles[1]
        
        # Falls q1 oder q3 None sind (weil Spalte leer ist), überspringen
        if q1 is None or q3 is None:
            print(f"{col_name:<25} | LEERE DATEN")
            continue

        # B. IQR Berechnung
        iqr = q3 - q1
        lower_limit = q1 - (1.5 * iqr)
        upper_limit = q3 + (1.5 * iqr)
        
        # C. Wie viele Werte verletzen diese Grenzen?
        outlier_count = df_calc.filter(
            (F.col(col_name) < lower_limit) | (F.col(col_name) > upper_limit)
        ).count()
        
        print(f"{col_name:<25} | {q1:<10.2f} | {q3:<10.2f} | {lower_limit:<12.2f} | {upper_limit:<12.2f} | {outlier_count:<8}")

# COMMAND ----------

# MAGIC %md
# MAGIC
# MAGIC # "BookedHours"

# COMMAND ----------



# COMMAND ----------

import pyspark.sql.functions as F

# ---------------------------------------------------------
# SETUP: Welchen KPI wollen wir untersuchen?
# ---------------------------------------------------------
target_kpi = "BookedHours"
context_col = "FullTimeEquivalents" # Hilft zu beurteilen, ob der Wert realistisch ist
df_ready= df_l4_active
print(f"--- DETEKTIV-ANALYSE FÜR: {target_kpi} ---")

# ---------------------------------------------------------
# TEIL 1: Die "Negativen" (Wer ist unter 0?)
# ---------------------------------------------------------
print(f"\n1. LISTE DER NEGATIVEN WERTE (Mögliche Fehler):")
negative_df = df_ready.filter(F.col(target_kpi) < 0)

if negative_df.count() > 0:
    negative_df.select(
        "PlantName", "PeriodDate", target_kpi, context_col, "Attendance"
    ).orderBy(F.col(target_kpi).asc()).show(10, truncate=False)
else:
    print("Keine negativen Werte gefunden! (Evtl. schon bereinigt?)")

# ---------------------------------------------------------
# TEIL 2: Die "Giganten" (Wer sind die Top 10 Höchsten?)
# ---------------------------------------------------------
print(f"\n2. LISTE DER HÖCHSTEN WERTE (Sind das echte Großwerke oder Fehler?):")
# Wir berechnen "Stunden pro FTE", um zu sehen, ob es logisch ist
# Normal: ~160 Stunden pro FTE im Monat. Wenn da 10.000 steht, ist es ein Fehler.
df_check = df_ready.withColumn(
    "Check_HoursPerPerson", 
    F.round(F.col(target_kpi) / F.when(F.col(context_col)==0, 1).otherwise(F.col(context_col)), 1)
)

df_check.select(
    "PlantName", "PeriodDate", target_kpi, context_col, "Check_HoursPerPerson"
).orderBy(F.col(target_kpi).desc()).show(10, truncate=False)

# ---------------------------------------------------------
# TEIL 3: Visualisierung (Boxplot)
# ---------------------------------------------------------
# Wir holen eine Stichprobe für die Grafik
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

print("\nErstelle Grafik...")
pdf_sample = df_ready.select(target_kpi).sample(fraction=0.1, seed=42).toPandas()

plt.figure(figsize=(12, 4))
sns.boxplot(x=pdf_sample[target_kpi], color="orange")
plt.title(f"Verteilung von {target_kpi} (Achten Sie auf Punkte weit rechts)", fontsize=14)
plt.xlabel("Stunden")
plt.grid(True, alpha=0.3)
plt.show()

# COMMAND ----------



# COMMAND ----------

# MAGIC %md
# MAGIC # Negative

# COMMAND ----------

import pyspark.sql.functions as F

# 1. Definieren Sie die Spalten, die Sie interessieren

check_cols= [
    "BookedHours",
    "NormalAttendance",
    "OwnAttendance",
    "SickLeaveHours",
    "VacationHours",
    "OvertimeHours",
    "ShiftedHours",
    "HiredPersonnelHours",
    "TemporaryWorkers",
    "OutsourcedHours",
    "FlexibleHours",
    "Attendance",
    "Efficiency",
    "FlexibilityPercentage",
    "SickPercentage",
    "CostCenterCost",
    "PersonnelCost",
    "DepreciationCost",
    "EnergyCost",
    "ContingentWorkforce",
    "OutsourcedServices",
    "UnitsProduced"
]

# Wir nutzen df_ready (oder df_l4_active, falls Sie die Rohdaten prüfen wollen)
# HINWEIS: Wenn Sie den Cleaning-Code von vorhin schon ausgeführt haben, 
# sind hier vielleicht schon alle 0! Zum Testen nehmen wir df_l4_active (Rohdaten).
df_test = df_l4_active

total_rows = df_test.count()

print(f"{'Spalte':<25} | {'Negativ (Anzahl)':<18} | {'Anteil (%)':<12}")
print("-" * 60)

for col_name in check_cols:
    if col_name in df_test.columns:
        # Wir filtern temporär nach negativen Werten
        neg_count = df_test.filter(F.col(col_name) < 0).count()
        
        # Prozent berechnen
        percent = (neg_count / total_rows) * 100
        
        # Nur anzeigen, wenn auch in der Spalte Daten sind (sonst Division durch Null Risiko)
        print(f"{col_name:<25} | {neg_count:<18} | {percent:.2f}%")

# COMMAND ----------



# COMMAND ----------



# COMMAND ----------

import pyspark.sql.functions as F

# Wir schauen uns VacationHours und ShiftedHours genauer an
kpis_to_check = ["VacationHours", "ShiftedHours","OvertimeHours","SickLeaveHours"]

print(f"{'KPI':<15} | {'Typ':<10} | {'Anzahl':<8} | {'Durchschnitt':<10} | {'Beispiel-Werte'}")
print("-" * 80)
df_ready = df_l4_active
for kpi in kpis_to_check:
    # 1. Analyse der NEGATIVEN (Normalfall?)
    neg_df = df_ready.filter(F.col(kpi) < 0)
    neg_count = neg_df.count()
    neg_avg = neg_df.select(F.avg(kpi)).collect()[0][0]
    neg_ex = [r[0] for r in neg_df.select(kpi).limit(3).collect()]
    
    print(f"{kpi:<15} | {'NEGATIV':<10} | {neg_count:<8} | {neg_avg:<10.2f} | {neg_ex}")

    # 2. Analyse der POSITIVEN (Korrektur oder Aufbau?)
    pos_df = df_ready.filter(F.col(kpi) > 0)
    pos_count = pos_df.count()
    
    if pos_count > 0:
        pos_avg = pos_df.select(F.avg(kpi)).collect()[0][0]
        pos_ex = [r[0] for r in pos_df.select(kpi).limit(3).collect()]
        print(f"{kpi:<15} | {'POSITIV':<10} | {pos_count:<8} | {pos_avg:<10.2f} | {pos_ex}")
    else:
        print(f"{kpi:<15} | {'POSITIV':<10} | {'0':<8} | {'-'*10} | Keine")
    
    print("-" * 80)

# COMMAND ----------

KPI      	Semantic Type	abs()	        Reason
ShiftedHours	Balance	❌ No	          Sign encodes increase vs. decrease
OvertimeHours	Balance	❌ No	          Negative = time-off compensation
VacationHours	Consumption	✅ Yes	      Quantity of leave taken
SickLeaveHours	Consumption	✅ Yes	       Quantity of sick leave

# COMMAND ----------



# COMMAND ----------



# COMMAND ----------

# MAGIC %md
# MAGIC 1.Usage (Volume): The system stores them as negative, but we need the positive amount (e.g., Vacation).
# MAGIC
# MAGIC 2.Balances (Direction): Negative means "reduction/time-off", Positive means "extra work". Do nothing (Keep sign).
# MAGIC
# MAGIC 3.Errors (Noise): Very few negative values ($<1\%$). These are physically impossible or booking errors. $\rightarrow$ Set to NULL.
# MAGIC

# COMMAND ----------

# MAGIC %md
# MAGIC Sign Must Be Preserved
# MAGIC ## ### # ShiftedHours (Flex-Time / Time Balance)
# MAGIC
# MAGIC Observed data pattern:
# MAGIC
# MAGIC Nearly 50/50 split between negative and positive values
# MAGIC
# MAGIC Negative values ≈ −240
# MAGIC
# MAGIC Positive values ≈ +259
# MAGIC
# MAGIC Interpretation:
# MAGIC This KPI represents a balance account (flex-time or shift exchange).
# MAGIC
# MAGIC
# MAGIC Negative values: Employees reduce accumulated hours (leave earlier / time off)
# MAGIC
# MAGIC Positive values: Employees accumulate hours (work longer)
# MAGIC
# MAGIC Decision: DO NOT APPLY abs()
# MAGIC
# MAGIC The sign is the key information.
# MAGIC Applying abs() would make flex-time reduction (−500) indistinguishable from overtime accumulation (+500), leading to severely misleading conclusions.
# MAGIC ## 
# MAGIC ## # OvertimeHours (Flex-Time Balance Behavior)
# MAGIC
# MAGIC Observed data pattern:
# MAGIC
# MAGIC 11,393 positive values (avg. +222 hours) → standard overtime accumulation
# MAGIC
# MAGIC 2,062 negative values (avg. −178 hours) → ~15% of observations
# MAGIC
# MAGIC Interpretation:
# MAGIC This KPI also behaves as a flex-time balance account.
# MAGIC
# MAGIC Positive: Overtime accumulation
# MAGIC
# MAGIC Negative: Time-off in lieu (overtime reduction)
# MAGIC
# MAGIC Decision: DO NOT APPLY abs()
# MAGIC
# MAGIC Negative values are meaningful and indicate compensation of previously accumulated overtime.
# MAGIC
# MAGIC 2. Consumption KPIs – Magnitude Is What Matters
# MAGIC
# MAGIC ## # VacationHours
# MAGIC
# MAGIC Observed data pattern:
# MAGIC
# MAGIC ~99% negative values (avg. −406)
# MAGIC
# MAGIC Few small positive values (≈ 0.001), mostly corrections
# MAGIC
# MAGIC Interpretation:
# MAGIC The system records vacation as a deduction from an entitlement balance.
# MAGIC
# MAGIC For analytical purposes (e.g. correlations like “more vacation → lower production”), we need the absolute consumed quantity.
# MAGIC
# MAGIC Decision: APPLY abs()
# MAGIC
# MAGIC We are interested in how many hours of vacation were taken, not the accounting sign.
# MAGIC
# MAGIC ## SickLeaveHours
# MAGIC
# MAGIC Observed data pattern:
# MAGIC
# MAGIC 12,403 negative values (avg. −194)
# MAGIC
# MAGIC Only 152 positive values (avg. ≈ 1.0)
# MAGIC
# MAGIC Interpretation:
# MAGIC This KPI behaves identically to VacationHours.
# MAGIC Sick leave is recorded as a deduction, and the few positive values are negligible corrections.
# MAGIC
# MAGIC Decision: APPLY abs()
# MAGIC
# MAGIC The analytical objective is the amount of sick leave taken, not balance direction.

# COMMAND ----------

import pyspark.sql.functions as F

# We continue working with df_ready
# ---------------------------------------------------------
# GROUP 1: USAGE / CONSUMPTION -> Apply ABS()
# ---------------------------------------------------------
# Logic: These have high negative percentages (>60%). 
# The system books them as a deduction, but for analysis, we need the quantity.

df_l4 = spark.read.table("gp_perfman_int.cur.gpr_ppr_cur_layer4__group_12")
df_l4_active = df_l4.filter(F.col("PlantStatus") == "active")

cols_to_absolute = [
    "VacationHours",    # 80% negative
    "SickLeaveHours"    # 64% negative
]

for col in cols_to_absolute:
    if col in df_ready.columns:
        df_ready = df_ready.withColumn(col, F.abs(F.col(col)))

# ---------------------------------------------------------
# GROUP 2: BALANCES / ACCOUNTS -> KEEP SIGN (Do nothing)
# ---------------------------------------------------------
# Logic: These have a mix of positive and negative values (>7% negative).
# Negative = Time off / Reduction. Positive = Extra work.
# We DO NOT touch these columns.
cols_to_keep_signed = [
    "OvertimeHours",          # 10% negative (Time off in lieu)
    "ShiftedHours",           # 15% negative (Shift swapping)
    "FlexibleHours",          # 8.5% negative (Flex account balance)
    "FlexibilityPercentage"   # 7.6% negative (Derived from Flex hours)
]

# (No code needed here, just listing them for your documentation)
# ---------------------------------------------------------
# GROUP 3: DATA ERRORS -> SET TO ZERO (0)
# ---------------------------------------------------------
# Logic: These have very low negative percentages (<1%).
# We interpret negative values as "No Activity" or "No Cost" and set them to 0.
cols_to_zero = [
    "BookedHours",            # 0.01%
    "NormalAttendance",       # 0.09%
    "OwnAttendance",          # 0.65%
    "HiredPersonnelHours",    # 0.03%
    "TemporaryWorkers",       # 0.03%
    "OutsourcedHours",        # 0.01%
    "Attendance",             # 0.14%
    "Efficiency",             # 0.09%
    "SickPercentage",         # 0.29%
    
    # Costs
    "CostCenterCost",         # 0.50%
    "PersonnelCost",          # 0.07%
    "DepreciationCost",       # 0.06%
    "EnergyCost",             # 0.68%
    "ContingentWorkforce",    # 0.55%
    "OutsourcedServices"      # 0.26%
]

for col in cols_to_zero:
    if col in df_ready.columns:
        # LOGIC CHANGE: 
        # If value < 0, set to 0.0, otherwise keep the value
        df_ready = df_ready.withColumn(
            col, 
            F.when(F.col(col) < 0, 0.0).otherwise(F.col(col))
        )

# ---------------------------------------------------------
# VERIFICATION
# ---------------------------------------------------------
print("Zero-Imputation completed.")

# Check BookedHours: Should have 0 negatives, and no NULLs created by this step
neg_count = df_ready.filter(F.col("BookedHours") < 0).count()
zero_count = df_ready.filter(F.col("BookedHours") == 0).count()

print(f"BookedHours negative count (Should be 0): {neg_count}")
print(f"BookedHours zero count (Should have increased): {zero_count}")

# COMMAND ----------

# MAGIC %md
# MAGIC ### # save new datenbank

# COMMAND ----------

# Save with a professional, readable name
new_table_name = "gp_perfman_int.cur.gpr_ppr_cur_layer4__group_12_clean"

df_ready.write \
    .mode("overwrite") \
    .format("delta") \
    .option("overwriteSchema", "true") \
    .saveAsTable(new_table_name)

print(f"Table saved successfully as: {new_table_name}")

# COMMAND ----------

# MAGIC %md
# MAGIC test

# COMMAND ----------

test

# COMMAND ----------

import pyspark.sql.functions as F

# 1. Define the lists based on your rules
# Group A: MUST BE POSITIVE (We applied ABS)
list_abs = ["VacationHours", "SickLeaveHours"]

# Group B: MUST BE ZERO-FLOORED (We changed negatives to 0)
list_zero = [
    "BookedHours", "NormalAttendance", "OwnAttendance", "HiredPersonnelHours",
    "TemporaryWorkers", "OutsourcedHours", "Attendance", "Efficiency", 
    "SickPercentage", "CostCenterCost", "PersonnelCost", "DepreciationCost", 
    "EnergyCost", "ContingentWorkforce", "OutsourcedServices"
]

# Group C: MUST KEEP NEGATIVES (We did nothing)
list_balance = ["OvertimeHours", "ShiftedHours", "FlexibleHours", "FlexibilityPercentage"]

# Combine them for the loop
all_cols_to_check = list_abs + list_zero + list_balance

print(f"{'KPI Name':<25} | {'Rule Applied':<15} | {'Negatives Left':<15} | {'Min Value':<10} | {'Status'}")
print("-" * 90)

for col_name in all_cols_to_check:
    if col_name in df_ready.columns:
        # Calculate stats
        neg_count = df_ready.filter(F.col(col_name) < 0).count()
        min_val = df_ready.select(F.min(col_name)).collect()[0][0]
        
        # Determine Status based on which group the column belongs to
        status = "UNKNOWN"
        
        # CHECK GROUP A (ABS) & GROUP B (ZERO) -> Should have 0 negatives
        if col_name in (list_abs + list_zero):
            if neg_count == 0:
                status = "✅ PASS"
            else:
                status = "❌ FAIL (Has Negatives)"
                
        # CHECK GROUP C (BALANCE) -> Should likely have negatives (otherwise we might have cleaned too much)
        elif col_name in list_balance:
            if neg_count > 0:
                status = "✅ PASS (Sign kept)"
            else:
                status = "⚠️ WARNING (No negatives?)"

        # Formatting for print
        min_str = f"{min_val:.2f}" if min_val is not None else "NULL"
        
        rule = "Set to 0" if col_name in list_zero else ("ABS" if col_name in list_abs else "Keep Sign")
        
        print(f"{col_name:<25} | {rule:<15} | {neg_count:<15} | {min_str:<10} | {status}")

# COMMAND ----------



# COMMAND ----------

# MAGIC %md
# MAGIC ### Frage 1: Logik-Check (Leute da, aber keine Stunden?)
# MAGIC ### 
# MAGIC FullTimeEquivalents (FTE) oder TemporaryWorkers oder OutsourcedHours > 0 sind, muss BookedHours eigentlich auch existieren (nicht NULL sein). Realität: Ja! Wenn Mitarbeiter im System stehen, aber 0 Stunden gebucht wurden, ist das eine Datenlücke, die wir füllen müssen (Imputation).

# COMMAND ----------

# Wir prüfen, ob Suzhou viele externe Stunden hat, die die hohe Last erklären
df_ready.filter(F.col("PlantName") == "Suzhou-LPT") \
    .select("PeriodDate", "BookedHours", "OutsourcedHours", "TemporaryWorkers", "FullTimeEquivalents") \
    .show(5)