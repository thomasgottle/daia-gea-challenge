# Databricks notebook source
# MAGIC %md
# MAGIC ###  layer 4 

# COMMAND ----------

# MAGIC %md
# MAGIC

# COMMAND ----------

df_l4 = spark.read.table(
    "gp_perfman_int.cur.gpr_ppr_cur_layer4__group_12"
)

#Filter to ACTIVE plants only
df_l4_active = df_l4.filter(F.col("PlantStatus") == "active")

# COMMAND ----------

display(df_l4_active)

# COMMAND ----------

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from pyspark.sql import functions as F
import pyspark.sql.functions as F
df_l4 = spark.read.table(


    "gp_perfman_int.cur.gpr_ppr_cur_layer4__group_12"

)



# Filter to ACTIVE plants only

df_l4_active = df_l4.filter(F.col("PlantStatus") == "active")



df_l4_active.select("PlantStatus").distinct().show()



# 1. IDENTIFY: Get all numeric columns from your active dataframe

# (Using df_l4_active from your previous successful check)

numeric_types = ("int", "bigint", "double", "float", "decimal")

kpi_list = [c for c, t in df_l4_active.dtypes if any(t.startswith(nt) for nt in numeric_types)]



# 2. CALCULATE: Missingness for all KPIs in one pass (Fast)

row_count = df_l4_active.count()

exprs = [F.sum(F.col(c).isNull().cast("int")).alias(c) for c in kpi_list]

missing_counts_dict = df_l4_active.select(exprs).collect()[0].asDict()



# 3. MAP: Define the categories using your NEW names
    

 

full_map = {

    "Workforce & Personnel": [

        "BookedHours", "FullTimeEquivalents",  "TheoreticalAttendance",
    "NormalAttendance", "OwnAttendance",  "SickLeaveHours","VacationHours","OvertimeHours", "ShiftedHours", "HiredPersonnelHours", "TemporaryWorkers","WorkingDays", "BudgetedHours", "OutsourcedHours"

    ],

    "Financial & Cost": [

       "CostCenterCost","PersonnelCost" ,"DepreciationCost", "EnergyCost" ,"ContingentWorkforceCost","ContingentWorkforce","OutsourcedServices"
   , "FlexibleHours"

    ],

    "Production & Capacity": [

       "UnitsProduced" 

    ],

    "Derived KPIs": [

      "Attendance","Efficiency","FlexibilityPercentage","SickPercentage"

    ]

}



# Flatten for lookup

category_lookup = {kpi: cat for cat, kpis in full_map.items() for kpi in kpis}



# 4. ASSEMBLE: Create the final table

final_results = []

for kpi, count in missing_counts_dict.items():

    pct = (count / row_count) * 100

    status = "no_missing" if count == 0 else ("fully_missing" if count == row_count else "partially_missing")

    category = category_lookup.get(kpi, "Other/Uncategorized")

    final_results.append((category, kpi, count, pct, status))



final_table_df = spark.createDataFrame(

    final_results,

    ["Category", "KPI", "MissingCount", "MissingPercent", "MissingStatus"]

).orderBy("Category", F.desc("MissingPercent"))



# Display the final result

display(final_table_df) 

# COMMAND ----------

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from pyspark.sql import functions as F

# 1. Use the specific layer you want to analyze (e.g., Layer 4 Active)
# df_active is already defined in your transformation script
target_df = df_active 

# 2. Updated Category Dictionary using your NEW names
refined_category_dict = {
    "Workforce & Personnel": [
        "HoursPerShift", "FullTimeEquivalents", "WorkingDays", "TheoreticalAttendance",
        "NormalAttendance", "OwnAttendance", "Attendance", "FlexibleHours", 
        "Efficiency", "FlexibilityPercentage", "SickPercentage", "BookedVsPlan",
        "UsedVsPlan", "UsedVsMax", "TemporaryWorkers", "VacationHours",
        "SickLeaveHours", "ShiftedHours", "OvertimeHours", "HiredPersonnelHours",
        "BookedHours", "PreviousPlanHours", "OutsourcedHours"
    ],
    "Production & Capacity": [
        "UnitsProduced", "UnitsOnTime", "ProducedUnitsCost"
    ],
    "Financial & Cost": [
        "CostPerProducedPiece", "HourlyCostAbsorption", "MaterialCostPerHour",
        "PersonnelCostPerHour", "PersonnelCostPerAbsorption", "CostCenterCost",
        "CostAbsorption", "PersonnelCost", "DepreciationCost", "EnergyCost",
        "CostAbsorptionCalculated", "ContingentWorkforceCost", "HourlyAppliedCost",
        "MaterialCost", "Performance"
    ],
    "Quality & Reliability": [
        "SupplierDefectPercentage", "ScrapConversionDefect", 
        "WarrantyCostVsSales", "QualityCostVsSales"
    ]
}

# 3. Efficient Single-Pass Missingness Calculation
# Get all column names that exist in the dataframe
existing_cols = target_df.columns
row_count = target_df.count()

# Calculate nulls for all columns at once
exprs = [F.mean(F.col(c).isNull().cast("double")).alias(c) for c in existing_cols]
missing_stats = target_df.select(exprs).collect()[0].asDict()

# 4. Map Stats to Categories
plot_data = []
for cat, kpis in refined_category_dict.items():
    for kpi in kpis:
        if kpi in missing_stats:
            pct = missing_stats[kpi] * 100
            plot_data.append({"KPI": kpi, "Category": cat, "MissingPercent": pct})

pdf = pd.DataFrame(plot_data)

# 5. Create the Visualization
pdf = pdf.sort_values(["Category", "MissingPercent"], ascending=[True, False])

plt.figure(figsize=(12, len(pdf) * 0.4))
sns.barplot(
    data=pdf,
    x="MissingPercent",
    y="KPI",
    hue="Category",
    dodge=False,
    palette="viridis"
)

plt.title(f"KPI Missingness Analysis (Active Plants - Layer 4)", fontsize=16)
plt.xlabel("% Missing")
plt.grid(axis='x', linestyle='--', alpha=0.5)
plt.tight_layout()
plt.show()

# COMMAND ----------

#Load Layer 4 data
df_l4 = spark.read.table(
    "gp_perfman_int.cur.gpr_ppr_cur_layer4__group_12"
)

#Filter to ACTIVE plants only
df_l4_active = df_l4.filter(F.col("PlantStatus") == "active")
df_l4_active.select("PlantStatus").distinct().show()

numeric_types = ("int", "bigint", "double", "float", "decimal")

exclude_cols = {
    "RecordID", "DatabaseKey", "Year", "Period", "PeriodDate",
    "PlantName", "PlantStatus", "LayerID", "LayerLevel",
    "Level2ID", "Level3ID", "Level4ID", "LayerKey",
    "Currency", "VersionType"
}

kpi_cols = [
    c for c, t in df_l4_active.dtypes
    if any(t.startswith(nt) for nt in numeric_types)
    and c not in exclude_cols
]

print(f"Number of KPI columns: {len(kpi_cols)}")




# COMMAND ----------



# COMMAND ----------

total_rows = df_l4_active.count()
print("Total active Layer 4 rows:", total_rows)


# COMMAND ----------

from pyspark.sql import functions as F

# Load Layer 4 data
df_l4 = spark.read.table(
    "gp_perfman_int.cur.gpr_ppr_cur_layer4__group_12"
)

# Filter to ACTIVE plants only
df_l4_active = df_l4.filter(F.col("PlantStatus") == "active")

df_l4_active.select("PlantStatus").distinct().show()

# Define numeric types
numeric_types = ("int", "bigint", "double", "float", "decimal")

# Columns to exclude (metadata / keys)
exclude_cols = {
    "RecordID", "DatabaseKey", "Year", "Period", "PeriodDate",
    "PlantName", "PlantStatus", "LayerID", "LayerLevel",
    "Level2ID", "Level3ID", "Level4ID", "LayerKey",
    "Currency", "VersionType"
}

# Identify KPI columns
kpi_cols = [
    c for c, t in df_l4_active.dtypes
    if any(t.startswith(nt) for nt in numeric_types)
    and c not in exclude_cols
]

print(f"Number of KPI columns: {len(kpi_cols)}")

# Optional sanity check
if not kpi_cols:
    raise ValueError("No KPI columns found – please check schema or filters.")


# COMMAND ----------

missing_exprs = [
    F.sum(F.when(F.col(c).isNull(), 1).otherwise(0)).alias(c)
    for c in kpi_cols
]

missing_counts_df = df_l4_active.select(missing_exprs)


# COMMAND ----------

kpi_missing = (
    kpi_missing
    .withColumn(
        "missing_status",
        F.when(F.col("missing_count") == 0, "no_missing")
         .when(F.col("missing_count") == total_rows, "fully_missing")
         .otherwise("partially_missing")
    )
    .orderBy(F.desc("missing_pct"))
)

display(kpi_missing)


# COMMAND ----------

from pyspark.sql import functions as F

# -------------------------------------------------
# 1. Load Layer 4 data
# -------------------------------------------------
df_l4 = spark.read.table(
    "gp_perfman_int.cur.gpr_ppr_cur_layer4__group_12"
)

# Filter to ACTIVE plants only
df_l4_active = df_l4.filter(F.col("PlantStatus") == "active")

df_l4_active.select("PlantStatus").distinct().show()

# Total rows (denominator)
row_count = df_l4_active.count()
print("Total active Layer 4 rows:", row_count)

# -------------------------------------------------
# 2. Identify KPI columns (numeric, no metadata)
# -------------------------------------------------
numeric_types = ("int", "bigint", "double", "float", "decimal")

exclude_cols = {
    "RecordID", "DatabaseKey", "Year", "Period", "PeriodDate",
    "PlantName", "PlantStatus", "LayerID", "LayerLevel",
    "Level2ID", "Level3ID", "Level4ID", "LayerKey",
    "Currency", "VersionType"
}

kpi_list = [
    c for c, t in df_l4_active.dtypes
    if any(t.startswith(nt) for nt in numeric_types)
    and c not in exclude_cols
]

print("Number of KPI columns:", len(kpi_list))

if not kpi_list:
    raise ValueError("No KPI columns found – check schema or filters.")

# -------------------------------------------------
# 3. Missing value calculation per KPI
# -------------------------------------------------
kpi_results = []

for c in kpi_list:
    missing_count = (
        df_l4_active
        .select(F.sum(F.when(F.col(c).isNull(), 1).otherwise(0)).alias("missing"))
        .collect()[0]["missing"]
    )

    missing_pct = (missing_count / row_count) * 100

    kpi_results.append((c, missing_count, missing_pct))

# -------------------------------------------------
# 4. Create KPI-level missingness DataFrame
# -------------------------------------------------
kpi_missing_df = spark.createDataFrame(
    kpi_results,
    ["KPI", "MissingCount", "MissingPercent"]
).orderBy(F.desc("MissingPercent"))

# -------------------------------------------------
# 5. Classify KPIs by missingness type
# -------------------------------------------------
kpi_missing_df = kpi_missing_df.withColumn(
    "MissingStatus",
    F.when(F.col("MissingCount") == 0, "no_missing")
     .when(F.col("MissingCount") == row_count, "fully_missing")
     .otherwise("partially_missing")
)

# -------------------------------------------------
# 6. Display results
# -------------------------------------------------
display(kpi_missing_df)

# Optional summary
kpi_missing_df.groupBy("MissingStatus").count().show()


# COMMAND ----------

display(
    kpi_missing_df.select("KPI", "MissingPercent")
)


# COMMAND ----------

from pyspark.sql import functions as F
from pyspark.sql.types import StringType


df_l4 = spark.read.table(
    "gp_perfman_int.cur.gpr_ppr_cur_layer4__group_12"
)

# Filter to ACTIVE plants only
df_l4_active = df_l4.filter(F.col("PlantStatus") == "active")

df_l4_active.select("PlantStatus").distinct().show()

# ---------------------------------------------------------
# 1. IDENTIFY: Target your specific KPI list from full_map
# ---------------------------------------------------------
# Extract all KPI names you expect from the dictionary
all_mapped_kpis = [kpi for sublist in full_map.values() for kpi in sublist]

# Only include columns that actually exist in the dataframe
kpi_list = [c for c in all_mapped_kpis if c in df_l4_active.columns]

# ---------------------------------------------------------
# 2. CALCULATE: Robust Missingness Calculation
# ---------------------------------------------------------
row_count = df_l4_active.count()

# Use F.when instead of casting to ensure all data types (h, LC, %) are handled
exprs = [F.sum(F.when(F.col(c).isNull(), 1).otherwise(0)).alias(c) for c in kpi_list]
missing_counts_dict = df_l4_active.select(exprs).collect()[0].asDict()

# 3. MAP: Define the categories using your NEW names


full_map = {
    "Workforce & Personnel": [
         "BookedHours", "FullTimeEquivalents",  "TheoreticalAttendance",
    "NormalAttendance", "OwnAttendance",  "SickLeaveHours","VacationHours","OvertimeHours", "ShiftedHours", "HiredPersonnelHours", "TemporaryWorkers","WorkingDays", "BudgetedHours", "OutsourcedHours"
    ],
    "Financial & Cost": [

       "CostCenterCost","PersonnelCost" ,"DepreciationCost", "EnergyCost" ,"ContingentWorkforceCost","ContingentWorkforce","OutsourcedServices"
   , "FlexibleHours"
    ],
    "Production & Capacity": [
     
       "UnitsProduced" 
    ],
    "Metadata & Structure": [
        "Level4Code", "Level3Code", "Level2Code", "RecordID", "DatabaseKey", 
        "Year", "Period", "PlantName", "LayerID", "LayerLevel", "Currency"
    ],
    
    "Derived KPIs": [

      "Attendance","Efficiency","FlexibilityPercentage","SickPercentage"]
}

# Flatten for lookup
category_lookup = {kpi: cat for cat, kpis in full_map.items() for kpi in kpis}

# 4. ASSEMBLE: Create the final table
final_results = []
for kpi, count in missing_counts_dict.items():
    pct = (count / row_count) * 100
    status = "no_missing" if count == 0 else ("fully_missing" if count == row_count else "partially_missing")
    category = category_lookup.get(kpi, "Other/Uncategorized")
    final_results.append((category, kpi, count, pct, status))

final_table_df = spark.createDataFrame(
    final_results, 
    ["Category", "KPI", "MissingCount", "MissingPercent", "MissingStatus"]
).orderBy("Category", F.desc("MissingPercent"))

# Display the final result
display(final_table_df)

# COMMAND ----------

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

# 1. Convert Spark DF to Pandas
pdf_final = final_table_df.toPandas()

# 2. Filter out Metadata to focus on the research KPIs
excluded_cats = ["Metadata & Structure", "Other/Uncategorized"]
pdf_paper = pdf_final[~pdf_final["Category"].isin(excluded_cats)].copy()

# 3. Dynamic height based on KPI count
plt.figure(figsize=(14, len(pdf_paper) * 0.4))

# 4. Use a color-blind friendly palette (mako or viridis)
ax = sns.barplot(
    data=pdf_paper,
    x="MissingPercent",
    y="KPI",
    hue="Category",
    dodge=False,
    palette="mako"
)

# 5. Add exact percentage labels to the end of each bar
for p in ax.patches:
    width = p.get_width()
    if width > 0:
        ax.text(width + 1, p.get_y() + p.get_height()/2 + 0.1, 
                f'{width:.1f}%', va='center', fontsize=10, weight='bold')

# 6. Final Polish
plt.title("Distribution of Missing Values across Industrial KPIs (Layer 4)", fontsize=16, weight='bold')
plt.xlabel("Percentage of Missing Records (%)", fontsize=12)
plt.ylabel("Key Performance Indicator", fontsize=12)
plt.xlim(0, 110) # Space for labels
plt.grid(axis='x', linestyle='--', alpha=0.4)
plt.legend(title="Business Category", bbox_to_anchor=(1.05, 1), loc='upper left')

plt.tight_layout()
plt.show()

# COMMAND ----------

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

# 1. Convert to Pandas
pdf_plot = final_table_df.toPandas()

# 2. Exclude Metadata and Uncategorized items
# This ensures only your core KPI categories are shown
excluded_categories = ["Metadata & Structure", "Other/Uncategorized"]
pdf_kpis_only = pdf_plot[~pdf_plot["Category"].isin(excluded_categories)].copy()

# 3. Sort for a clean visual flow
pdf_kpis_only = pdf_kpis_only.sort_values(["Category", "MissingPercent"], ascending=[True, False])

# 4. Set dynamic height based on the remaining KPIs
dynamic_height = max(8, len(pdf_kpis_only) * 0.4)

plt.figure(figsize=(14, dynamic_height))

# 5. Create the Bar Plot
ax = sns.barplot(
    data=pdf_kpis_only,
    x="MissingPercent",
    y="KPI",
    hue="Category",
    dodge=False,
    palette="viridis"
)

# 6. Styling and Labels
plt.title("Layer 4 KPI Missingness Analysis (Excluding Metadata)", fontsize=18, pad=20)
plt.xlabel("% Missing", fontsize=14)
plt.ylabel("KPI Name", fontsize=14)
plt.xlim(0, 105) # Leave room for the percentage labels
plt.grid(axis='x', linestyle='--', alpha=0.7)
plt.legend(title="Category", bbox_to_anchor=(1.02, 1), loc='upper left', fontsize=12)

# 7. Add percentage labels to the bars
for p in ax.patches:
    width = p.get_width()
    if width >= 0: 
        ax.text(width + 1, p.get_y() + p.get_height()/2 + 0.1, 
                f'{width:.1f}%', va='center', fontsize=10)

plt.tight_layout()
plt.show()

# COMMAND ----------

# MAGIC %md
# MAGIC ## Workforce & Personnel & Cost
# MAGIC
# MAGIC

# COMMAND ----------

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

# 1. Convert to Pandas
pdf_plot = final_table_df.toPandas()

# ---------------------------------------------------------
# CHANGE 2: Filter for ONLY Workforce & Personnel
# ---------------------------------------------------------
pdf_workforce_only = pdf_plot[pdf_plot["Category"] == "Workforce & Personnel"].copy()

# 3. Sort by MissingPercent for a clear ranking
pdf_workforce_only = pdf_workforce_only.sort_values("MissingPercent", ascending=False)

# 4. Set dynamic height (0.5 inches per KPI for better readability)
dynamic_height = max(6, len(pdf_workforce_only) * 0.5)

plt.figure(figsize=(14, dynamic_height))

# 5. Create the Bar Plot
# We use a single color (e.g., "teal" or "viridis") since there is only one category
ax = sns.barplot(
    data=pdf_workforce_only,
    x="MissingPercent",
    y="KPI",
    color="#2a9d8f", # Professional teal color
    dodge=False
)

# 6. Styling and Labels
plt.title("Workforce & Personnel: KPI Missingness Profile", fontsize=18, pad=20, weight='bold')
plt.xlabel("% Missing", fontsize=14)
plt.ylabel("KPI Name", fontsize=14)
plt.xlim(0, 110) # Room for percentage text
plt.grid(axis='x', linestyle='--', alpha=0.5)

# 7. Add percentage labels to the bars
for p in ax.patches:
    width = p.get_width()
    ax.text(width + 1, p.get_y() + p.get_height()/2 + 0.1, 
            f'{width:.1f}%', va='center', fontsize=11, weight='bold')

plt.tight_layout()
plt.show()

# COMMAND ----------

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from pyspark.sql import functions as F

# 1. Define the KPIs you want to investigate (focused on high missingness)
investigation_kpis = [
  "ContingentWorkforceCost"
,
 "BudgetedHours"
,
"BookedHours",
 "FullTimeEquivalents",
"WorkingDays"
]

# 2. Calculate missingness % per Plant and per KPI in one pass
# We group by PlantName to see the geographical distribution
pivot_exprs = [
    F.mean(F.col(c).isNull().cast("double")).alias(c) 
    for c in investigation_kpis if c in df_l4_active.columns
]

plant_missing_df = df_l4_active.groupby("PlantName").agg(*pivot_exprs)

# 3. Convert to Pandas for visualization
pdf_heatmap = plant_missing_df.toPandas()
pdf_heatmap.set_index("PlantName", inplace=True)

# Multiply by 100 to get percentages
pdf_heatmap = pdf_heatmap * 100

# 4. Plotting the Heatmap
# We use a height of 15 to ensure all plant names are readable
plt.figure(figsize=(16, 15))

sns.heatmap(
    pdf_heatmap, 
    annot=True,          # Shows the actual % in the cell
    fmt=".0f",           # Rounds to whole numbers for clarity
    cmap="YlGnBu",       # Light to dark color scale
    cbar_kws={'label': '% Missing'},
    linewidths=.5
)

plt.title("Heatmap: % Missing Values by Plant and KPI (Active Plants)", fontsize=18, pad=20)
plt.xlabel("Key Performance Indicators (KPIs)", fontsize=14)
plt.ylabel("Plant Name", fontsize=14)
plt.tight_layout()
plt.show()

# COMMAND ----------

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from pyspark.sql import functions as F
# -------------------------------------------------
df_l4 = spark.read.table(
    "gp_perfman_int.cur.gpr_ppr_cur_layer4__group_12"
)

# Filter to ACTIVE plants only
df_l4_inactive = df_l4.filter(F.col("PlantStatus") == "inactive")

# 1. Define the KPIs you want to investigate (focused on high missingness)
investigation_kpis = [
  "ContingentWorkforceCost"
,
 "BudgetedHours"
,
"BookedHours",
 "FullTimeEquivalents",
"WorkingDays"
]

# 2. Calculate missingness % per Plant and per KPI in one pass
# We group by PlantName to see the geographical distribution
pivot_exprs = [
    F.mean(F.col(c).isNull().cast("double")).alias(c) 
    for c in investigation_kpis if c in df_l4_inactive.columns
]

plant_missing_df = df_l4_inactive.groupby("PlantName").agg(*pivot_exprs)

# 3. Convert to Pandas for visualization
pdf_heatmap = plant_missing_df.toPandas()
pdf_heatmap.set_index("PlantName", inplace=True)

# Multiply by 100 to get percentages
pdf_heatmap = pdf_heatmap * 100

# 4. Plotting the Heatmap
# We use a height of 15 to ensure all plant names are readable
plt.figure(figsize=(16, 15))

sns.heatmap(
    pdf_heatmap, 
    annot=True,          # Shows the actual % in the cell
    fmt=".0f",           # Rounds to whole numbers for clarity
    cmap="YlGnBu",       # Light to dark color scale
    cbar_kws={'label': '% Missing'},
    linewidths=.5
)

plt.title("Heatmap: % Missing Values by Plant and KPI (inactive Plants)", fontsize=18, pad=20)
plt.xlabel("Key Performance Indicators (KPIs)", fontsize=14)
plt.ylabel("Plant Name", fontsize=14)
plt.tight_layout()
plt.show()

# COMMAND ----------

# MAGIC %md
# MAGIC ### df_layerBU 
# MAGIC

# COMMAND ----------

df_l4_bu = spark.read.table(
    "gp_perfman_int.cur.gpr_ppr_cur_layerbu__group_12"
)

#Filter to ACTIVE plants only
df_l4_bu_active = df_l4.filter(F.col("PlantStatus") == "active")

# COMMAND ----------

display(df_l4_bu_active)

# COMMAND ----------



# 1. IDENTIFY: Get all numeric columns from your active dataframe

# (Using df_l4_active from your previous successful check)

numeric_types = ("int", "bigint", "double", "float", "decimal")

kpi_list = [c for c, t in df_l4_bu_active.dtypes if any(t.startswith(nt) for nt in numeric_types)]



# 2. CALCULATE: Missingness for all KPIs in one pass (Fast)

row_count = df_l4_bu_active.count()

exprs = [F.sum(F.col(c).isNull().cast("int")).alias(c) for c in kpi_list]

missing_counts_dict = df_l4_bu_active.select(exprs).collect()[0].asDict()



# 3. MAP: Define the categories using your NEW names

full_map = {

    "Workforce & Personnel": [

        "HoursPerShift", "FullTimeEquivalents", "WorkingDays", "TheoreticalAttendance",

        "NormalAttendance", "OwnAttendance", "Attendance", "FlexibleHours",

        "Efficiency", "FlexibilityPercentage", "SickPercentage", "BookedVsPlan",

        "UsedVsPlan", "UsedVsMax", "TemporaryWorkers", "VacationHours",

        "SickLeaveHours", "ShiftedHours", "OvertimeHours", "HiredPersonnelHours",

        "BookedHours", "PreviousPlanHours", "OutsourcedHours", "BudgetedHours"

    ],

    "Financial & Cost": [

        "CostPerProducedPiece", "HourlyCostAbsorption", "MaterialCostPerHour",

        "PersonnelCostPerHour", "PersonnelCostPerAbsorption", "CostCenterCost",

        "CostAbsorption", "PersonnelCost", "DepreciationCost", "EnergyCost",

        "CostAbsorptionCalculated", "ContingentWorkforceCost", "HourlyAppliedCost",

        "MaterialCost", "Performance", "OutsourcedServices", "ContingentWorkforce"

    ],

    "Production & Capacity": [

        "UnitsProduced", "UnitsOnTime", "ProducedUnitsCost"

    ],

    "Metadata & Structure": [

        "Level4Code", "Level3Code", "Level2Code", "RecordID", "DatabaseKey",

        "Year", "Period", "PlantName", "LayerID", "LayerLevel", "Currency"

    ]

}



# Flatten for lookup

category_lookup = {kpi: cat for cat, kpis in full_map.items() for kpi in kpis}



# 4. ASSEMBLE: Create the final table

final_results = []

for kpi, count in missing_counts_dict.items():

    pct = (count / row_count) * 100

    status = "no_missing" if count == 0 else ("fully_missing" if count == row_count else "partially_missing")

    category = category_lookup.get(kpi, "Other/Uncategorized")

    final_results.append((category, kpi, count, pct, status))



final_table_df = spark.createDataFrame(

    final_results,

    ["Category", "KPI", "MissingCount", "MissingPercent", "MissingStatus"]

).orderBy("Category", F.desc("MissingPercent"))



# Display the final result

display(final_table_df) 

# COMMAND ----------

from pyspark.sql import functions as F

# 1. LOAD: Use the specific Budget table created in your Silver-to-Gold pipeline
df_bu = spark.read.table("gp_perfman_int.cur.gpr_ppr_cur_layerbu__group_12")

# 2. FILTER: Focus on ACTIVE plants for research consistency
df_bu_active = df_bu.filter(F.col("PlantStatus") == "active")
row_count_bu = df_bu_active.count()

print(f"Total Active Budget Rows: {row_count_bu}")

# 3. IDENTIFY: Target the same KPIs used in your Actuals analysis
# This allows for a perfect "Apples-to-Apples" comparison
all_mapped_kpis = [kpi for sublist in full_map.values() for kpi in sublist]
kpi_list_bu = [c for c in all_mapped_kpis if c in df_bu_active.columns]

# 4. CALCULATE: Missingness in one pass
if row_count_bu > 0:
    exprs_bu = [F.sum(F.when(F.col(c).isNull(), 1).otherwise(0)).alias(c) for c in kpi_list_bu]
    missing_dict_bu = df_bu_active.select(exprs_bu).collect()[0].asDict()

    # 5. ASSEMBLE: Create the final Budget Missingness Table
    budget_results = []
    for kpi, count in missing_dict_bu.items():
        pct = (count / row_count_bu) * 100
        status = "no_missing" if count == 0 else ("fully_missing" if count == row_count_bu else "partially_missing")
        category = category_lookup.get(kpi, "Other/Uncategorized")
        budget_results.append((category, kpi, count, pct, status))

    final_budget_table_df = spark.createDataFrame(
        budget_results, 
        ["Category", "KPI", "MissingCount", "MissingPercent", "MissingStatus"]
    ).orderBy("Category", F.desc("MissingPercent"))

    # Display results
    display(final_budget_table_df)
else:
    print("No active rows found in Budget layer. Check your 'PlantStatus' column.")

# COMMAND ----------

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

# 1. Convert to Pandas
pdf_plot = final_table_df.toPandas()

# ---------------------------------------------------------
# CHANGE 2: Filter for ONLY Workforce & Personnel
# ---------------------------------------------------------
pdf_workforce_only = pdf_plot[pdf_plot["Category"] == "Workforce & Personnel"].copy()

# 3. Sort by MissingPercent for a clear ranking
pdf_workforce_only = pdf_workforce_only.sort_values("MissingPercent", ascending=False)

# 4. Set dynamic height (0.5 inches per KPI for better readability)
dynamic_height = max(6, len(pdf_workforce_only) * 0.5)

plt.figure(figsize=(14, dynamic_height))

# 5. Create the Bar Plot
# We use a single color (e.g., "teal" or "viridis") since there is only one category
ax = sns.barplot(
    data=pdf_workforce_only,
    x="MissingPercent",
    y="KPI",
    color="#2a9d8f", # Professional teal color
    dodge=False
)

# 6. Styling and Labels
plt.title("Workforce & Personnel: KPI Missingness Profile", fontsize=18, pad=20, weight='bold')
plt.xlabel("% Missing", fontsize=14)
plt.ylabel("KPI Name", fontsize=14)
plt.xlim(0, 110) # Room for percentage text
plt.grid(axis='x', linestyle='--', alpha=0.5)

# 7. Add percentage labels to the bars
for p in ax.patches:
    width = p.get_width()
    ax.text(width + 1, p.get_y() + p.get_height()/2 + 0.1, 
            f'{width:.1f}%', va='center', fontsize=11, weight='bold')

plt.tight_layout()
plt.show()

# COMMAND ----------

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from pyspark.sql import functions as F

# 1. Define the layers and their corresponding table names
layers = {
    "Layer 2": "gp_perfman_int.cur.gpr_ppr_cur_layer2__group_12",
    "Layer 3": "gp_perfman_int.cur.gpr_ppr_cur_layer3__group_12",
    "Layer 4": "gp_perfman_int.cur.gpr_ppr_cur_layer4__group_12",
    "Budget":  "gp_perfman_int.cur.gpr_ppr_cur_layerbu__group_12"
}

# 2. Define the target Workforce KPIs
investigation_kpis = [
  "ContingentWorkforceCost"
,
 "BudgetedHours"
,
"BookedHours",
 "FullTimeEquivalents",
"WorkingDays"
]

all_layer_results = []

# 3. Loop through each layer to calculate missingness
for layer_name, table_path in layers.items():
    # Load and filter for active plants
    df_temp = spark.read.table(table_path).filter(F.col("PlantStatus") == "active")
    row_count = df_temp.count()
    
    if row_count > 0:
        # Determine which KPIs exist in this specific layer
        existing_kpis = [c for c in investigation_kpis if c in df_temp.columns]
        
        # Calculate missingness
        exprs = [F.sum(F.when(F.col(c).isNull(), 1).otherwise(0)).alias(c) for c in existing_kpis]
        missing_counts = df_temp.select(exprs).collect()[0].asDict()
        
        for kpi, count in missing_counts.items():
            all_layer_results.append({
                "Layer": layer_name,
                "KPI": kpi,
                "MissingPercent": (count / row_count) * 100
            })

# 4. Convert to Pandas for visualization
pdf_comparison = pd.DataFrame(all_layer_results)

# 5. Plotting the Comparison
plt.figure(figsize=(16, 12))

# Use a grouped bar chart (hue="Layer")
ax = sns.barplot(
    data=pdf_comparison,
    x="MissingPercent",
    y="KPI",
    hue="Layer",
    palette="viridis"
)

# Styling for research paper
plt.title("Comparative Missingness Analysis: Across Data Layers active Plants", fontsize=18, weight='bold', pad=20)
plt.xlabel("Percentage Missing (%)", fontsize=14)
plt.ylabel("Key Performance Indicator", fontsize=14)
plt.xlim(0, 115)
plt.grid(axis='x', linestyle='--', alpha=0.5)
plt.legend(title="Data Layer", bbox_to_anchor=(1.02, 1), loc='upper left')

# Add percentage labels
for p in ax.patches:
    width = p.get_width()
    if width > 0:
        ax.text(width + 1, p.get_y() + p.get_height()/2 + 0.1, 
                f'{width:.1f}%', va='center', fontsize=9)

plt.tight_layout()
plt.show()

# COMMAND ----------

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from pyspark.sql import functions as F

# 1. Define the layers and their corresponding table names
layers = {
    "Layer 2": "gp_perfman_int.cur.gpr_ppr_cur_layer2__group_12",
    "Layer 3": "gp_perfman_int.cur.gpr_ppr_cur_layer3__group_12",
    "Layer 4": "gp_perfman_int.cur.gpr_ppr_cur_layer4__group_12",
    "Budget":  "gp_perfman_int.cur.gpr_ppr_cur_layerbu__group_12"
}

# 2. Define the target Workforce KPIs
investigation_kpis = [
  "ContingentWorkforceCost"
,
 "BudgetedHours"
,
"BookedHours",
 "FullTimeEquivalents",
"WorkingDays"
]

all_layer_results = []

# 3. Loop through each layer to calculate missingness
for layer_name, table_path in layers.items():
    # Load and filter for active plants
    df_temp = spark.read.table(table_path).filter(F.col("PlantStatus") == "inactive")
    row_count = df_temp.count()
    
    if row_count > 0:
        # Determine which KPIs exist in this specific layer
        existing_kpis = [c for c in investigation_kpis if c in df_temp.columns]
        
        # Calculate missingness
        exprs = [F.sum(F.when(F.col(c).isNull(), 1).otherwise(0)).alias(c) for c in existing_kpis]
        missing_counts = df_temp.select(exprs).collect()[0].asDict()
        
        for kpi, count in missing_counts.items():
            all_layer_results.append({
                "Layer": layer_name,
                "KPI": kpi,
                "MissingPercent": (count / row_count) * 100
            })

# 4. Convert to Pandas for visualization
pdf_comparison = pd.DataFrame(all_layer_results)

# 5. Plotting the Comparison
plt.figure(figsize=(16, 12))

# Use a grouped bar chart (hue="Layer")
ax = sns.barplot(
    data=pdf_comparison,
    x="MissingPercent",
    y="KPI",
    hue="Layer",
    palette="viridis"
)

# Styling for research paper
plt.title("Comparative Missingness Analysis: Across Data Layers inactive Plnats(Workforce KPIs)", fontsize=18, weight='bold', pad=20)
plt.xlabel("Percentage Missing (%)", fontsize=14)
plt.ylabel("Key Performance Indicator", fontsize=14)
plt.xlim(0, 115)
plt.grid(axis='x', linestyle='--', alpha=0.5)
plt.legend(title="Data Layer", bbox_to_anchor=(1.02, 1), loc='upper left')

# Add percentage labels
for p in ax.patches:
    width = p.get_width()
    if width > 0:
        ax.text(width + 1, p.get_y() + p.get_height()/2 + 0.1, 
                f'{width:.1f}%', va='center', fontsize=9)

plt.tight_layout()
plt.show()

# COMMAND ----------

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from pyspark.sql import functions as F

# 1. Define the layers and target KPIs
layers = {
    "Layer 2": "gp_perfman_int.cur.gpr_ppr_cur_layer2__group_12",
    "Layer 3": "gp_perfman_int.cur.gpr_ppr_cur_layer3__group_12",
    "Layer 4": "gp_perfman_int.cur.gpr_ppr_cur_layer4__group_12",
    "Budget":  "gp_perfman_int.cur.gpr_ppr_cur_layerbu__group_12"
}

investigation_kpis = [
  "ContingentWorkforceCost"
,
 "BudgetedHours"
,
"BookedHours",
 "FullTimeEquivalents",
"WorkingDays"
]

all_results = []

# 2. Loop through each layer and both statuses
for status in ["active", "inactive"]:
    for layer_name, table_path in layers.items():
        df_temp = spark.read.table(table_path).filter(F.col("PlantStatus") == status)
        row_count = df_temp.count()
        
        if row_count > 0:
            existing_kpis = [c for c in investigation_kpis if c in df_temp.columns]
            exprs = [F.sum(F.when(F.col(c).isNull(), 1).otherwise(0)).alias(c) for c in existing_kpis]
            missing_counts = df_temp.select(exprs).collect()[0].asDict()
            
            for kpi, count in missing_counts.items():
                all_results.append({
                    "Status": status,
                    "Layer": layer_name,
                    "KPI": kpi,
                    "MissingPercent": (count / row_count) * 100
                })

# 3. Convert to Pandas for visualization
pdf_comparison = pd.DataFrame(all_results)

## 4. Plotting: Side-by-Side Comparison with Bar Labels
g = sns.catplot(
    data=pdf_comparison, kind="bar",
    x="MissingPercent", y="KPI", hue="Layer", col="Status",
    palette="viridis", height=10, aspect=0.8
)

# Iterate through the subplots (Active and Inactive) to add labels
for ax in g.axes.flat:
    for p in ax.patches:
        width = p.get_width()
        # Only add a label if there is a bar (width > 0)
        if width > 0:
            ax.text(
                width + 1,               # Position text slightly to the right of the bar
                p.get_y() + p.get_height() / 2, 
                f'{width:.1f}%',         # Format as 1 decimal place percentage
                va='center',             # Center vertically
                fontsize=9
            )

g.set_axis_labels("Percentage Missing (%)", "KPI Name")
g.set_titles("{col_name} Plants")
g.set(xlim=(0, 115)) # Give extra room for the text labels
plt.show()

# COMMAND ----------

# Check what statuses actually exist in the table
df_l4.select("PlantStatus").distinct().show()

# Count records by status
df_l4.groupBy("PlantStatus").count().show()

# COMMAND ----------

from pyspark.sql import functions as F

# 1. Define the layers and paths
layers = {
    "Layer 2": "gp_perfman_int.cur.gpr_ppr_cur_layer2__group_12",
    "Layer 3": "gp_perfman_int.cur.gpr_ppr_cur_layer3__group_12",
    "Layer 4": "gp_perfman_int.cur.gpr_ppr_cur_layer4__group_12",
    "Budget":  "gp_perfman_int.cur.gpr_ppr_cur_layerbu__group_12"
}

summary_data = []

# 2. Loop through and get counts
for layer_name, path in layers.items():
    df = spark.read.table(path)
    
    # Get counts grouped by status
    counts = df.groupBy("PlantStatus").count().collect()
    
    for row in counts:
        summary_data.append((layer_name, row['PlantStatus'], row['count']))

# 3. Create a summary DataFrame for display
distribution_df = spark.createDataFrame(summary_data, ["Layer", "Status", "RecordCount"])
display(distribution_df.orderBy("Layer", "Status"))

# COMMAND ----------

# 1. Create a "Nullity" DataFrame (1 if missing, 0 if present)
# We only use the workforce columns
nullity_pdf = df_l4_active.select([
    F.col(c).isNull().cast("int").alias(c) 
    for c in investigation_kpis if c in df_l4_active.columns
]).toPandas()

# 2. Calculate the correlation between "holes"
# A high correlation (close to 1.0) means if one is missing, the other is too.
corr_matrix = nullity_pdf.corr()

# 3. Plot the Correlation Matrix
plt.figure(figsize=(12, 10))
sns.heatmap(
    corr_matrix, 
    annot=True, 
    cmap="RdBu_r",        # Red for positive correlation, Blue for negative
    center=0,
    fmt=".2f"
)

plt.title("Nullity Correlation: Which KPIs go missing together?", fontsize=16, weight='bold', pad=20)
plt.tight_layout()
plt.show()

# COMMAND ----------

# MAGIC %md
# MAGIC

# COMMAND ----------

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

# 1. Prepare data from both statuses (assuming df_l4 contains both)
# We look at the relationship between Attendance and BookedHours
cols = ["Attendance", "BookedHours", "PlantStatus"]
pdf_compare = df_l4.select(cols).filter(F.col("BookedHours").isNotNull()).toPandas()

# 2. Plot Regressions to see if the 'Pattern' is the same
plt.figure(figsize=(10, 6))
sns.lmplot(data=pdf_compare, x="Attendance", y="BookedHours", hue="PlantStatus", scatter_kws={'alpha':0.3})

plt.title("Pattern Validation: Is Inactive data a good model for Active data?", fontsize=14)
plt.show()

# COMMAND ----------

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

# 1. FILTER: Create a "Clean" dataframe with only valid BudgetedHours
# We cast to double to ensure plotting works
df_l4 = spark.read.table(
    "gp_perfman_int.cur.gpr_ppr_cur_layer4__group_12"
)

# Filter to ACTIVE plants only

df_l4_active = df_l4.filter(F.col("PlantStatus") == "active")

df_budget_clean = df_l4_active.filter(F.col("BudgetedHours").isNotNull()) \
                              .withColumn("BudgetedHours", F.col("BudgetedHours").cast("double")) \
                              .withColumn("BookedHours", F.col("BookedHours").cast("double")) \
                              .toPandas()

# Convert PeriodDate to datetime for proper plotting
df_budget_clean["PeriodDate"] = pd.to_datetime(df_budget_clean["PeriodDate"])

print(f"Rows with valid BudgetedHours: {len(df_budget_clean)}")

# ---------------------------------------------------------
# PLOT 1: Temporal Analysis (When do we have data?)
# ---------------------------------------------------------
plt.figure(figsize=(14, 6))
sns.scatterplot(
    data=df_budget_clean, 
    x="PeriodDate", 
    y="BudgetedHours", 
    hue="PlantName", 
    palette="viridis",
    s=100
)
plt.title("Timeline: When is 'BudgetedHours' available?", fontsize=16)
plt.grid(True, linestyle="--", alpha=0.6)
plt.show()

# ---------------------------------------------------------
# PLOT 2: Relationship with Production Area
# ---------------------------------------------------------
plt.figure(figsize=(14, 6))
sns.boxplot(
    data=df_budget_clean,
    x="ProductionArea",
    y="BudgetedHours",
    palette="coolwarm"
)
plt.title("Distribution of BudgetedHours by Production Area", fontsize=16)
plt.xticks(rotation=45, ha='right')
plt.show()

# ---------------------------------------------------------
# PLOT 3: Budget vs. Actual (Correlation)
# ---------------------------------------------------------
plt.figure(figsize=(10, 8))
sns.regplot(
    data=df_budget_clean, 
    x="BudgetedHours", 
    y="BookedHours", 
    scatter_kws={'alpha':0.5}, 
    line_kws={'color':'red'}
)
plt.title(f"Correlation: Budgeted vs. Booked Hours (R={df_budget_clean['BudgetedHours'].corr(df_budget_clean['BookedHours']):.2f})", fontsize=16)
plt.grid(True)
plt.show()

# COMMAND ----------

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import pyspark.sql.functions as F


# 1. FILTER: Create a "Clean" dataframe with only valid BudgetedHours
# We cast to double to ensure plotting works
df_l4 = spark.read.table(
    "gp_perfman_int.cur.gpr_ppr_cur_layer4__group_12"
)

# Filter to ACTIVE plants only

df_l4_active = df_l4.filter(F.col("PlantStatus") == "active")

# 1. Strategie: Wir filtern NICHT. Wir markieren stattdessen.
# 1 = Daten vorhanden, 0 = Daten fehlen (Null)
df_availability = df_l4_active.select("PlantName", "PeriodDate", "BudgetedHours") \
    .withColumn("HasBudget", F.when(F.col("BudgetedHours").isNotNull(), 1).otherwise(0)) \
    .toPandas()

# 2. Datum für die X-Achse aufbereiten
df_availability["PeriodDate"] = pd.to_datetime(df_availability["PeriodDate"])
# Wir kürzen das Datum auf "Jahr-Monat" für eine saubere Spaltenstruktur
df_availability["YearMonth"] = df_availability["PeriodDate"].dt.to_period("M")

# 3. Pivot-Tabelle erstellen (Matrix-Format)
# Zeilen = Werke (Plants)
# Spalten = Zeit (Monate)
# Wert = Hat Budget? (1 oder 0)
heatmap_matrix = df_availability.pivot_table(
    index="PlantName", 
    columns="YearMonth", 
    values="HasBudget", 
    aggfunc="max"  # Falls es mehrere Einträge pro Monat gibt, reicht ein "Ja"
).fillna(0) # Alles was leer bleibt, ist definitiv "0" (Fehlend)

# 4. Visualisierung der Lücken
plt.figure(figsize=(24, 12)) # Großes Format für Details
sns.heatmap(
    heatmap_matrix, 
    cmap="RdYlGn",  # Rot (0) bis Grün (1)
    cbar=False,     # Legende brauchen wir nicht (nur Ja/Nein)
    linewidths=0.05, 
    linecolor='white' # Kleine weiße Linien zur Trennung
)

plt.title("Die 'Wahrheit' über BudgetedHours: Rot = Fehlend, Grün = Vorhanden", fontsize=20, weight='bold', pad=20)
plt.ylabel("Werk (PlantName)", fontsize=14)
plt.xlabel("Zeitraum (Jahr-Monat)", fontsize=14)
plt.xticks(rotation=90) # Datum vertikal, damit es lesbar ist
plt.tight_layout()
plt.show()

# COMMAND ----------

# MAGIC %md
# MAGIC

# COMMAND ----------



# COMMAND ----------

import pyspark.sql.functions as F
df_l4 = spark.read.table(
    "gp_perfman_int.cur.gpr_ppr_cur_layer4__group_12"
)

# Filter to ACTIVE plants only

df_l4_active = df_l4.filter(F.col("PlantStatus") == "active")
# 1. Filter for rows where both values exist (to avoid comparing Nulls)
df_check = df_l4_active.filter(
    F.col("BookedHours").isNotNull() & 
    F.col("PreviousPlanHours").isNotNull()
)

# 2. Calculate the difference
df_check = df_check.withColumn("Diff", F.col("BookedHours") - F.col("PreviousPlanHours"))

# 3. Count strict matches
total_count = df_check.count()
exact_matches = df_check.filter(F.col("Diff") == 0).count()

print(f"Total Rows with both values: {total_count}")
print(f"Rows where Booked == PreviousPlan: {exact_matches}")
print(f"Percentage of Duplicate Data: {(exact_matches/total_count)*100:.1f}%")

# 4. Visualization: The "Truth" Plot
# If all dots are on the red line, the data is a copy.
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

pdf_check = df_check.select("BookedHours", "PreviousPlanHours", "PlantName").toPandas()

plt.figure(figsize=(10, 8))
sns.scatterplot(data=pdf_check, x="PreviousPlanHours", y="BookedHours", alpha=0.3)
# Add a diagonal line for reference
plt.plot([0, pdf_check["BookedHours"].max()], [0, pdf_check["BookedHours"].max()], 'r--', linewidth=2)

plt.title("Identity Check: Is 'PreviousPlan' just a copy of 'BookedHours'?", fontsize=16)
plt.grid(True)
plt.show()

# COMMAND ----------

# Wir berechnen die Korrelation zwischen BookedHours und PreviousPlanHours
correlation = df_l4_active.stat.corr("BookedHours", "PreviousPlanHours")

print(f"Die Korrelation ist: {correlation}")

# COMMAND ----------

from pyspark.sql import functions as F
from pyspark.sql.types import DoubleType

# 1. Ihre Liste der kritischen KPIs
kpis_to_check = [
    "BudgetedHours", "PreviousPlanHours", "OutsourcedHours", "BookedHours", 
    "ShiftedHours", "HiredPersonnelHours", "OvertimeHours", "SickLeaveHours", 
    "VacationHours", "FullTimeEquivalents", "WorkingDays", "Attendance"
]

print(f"{'KPI Name':<25} | {'Datentyp':<10} | {'Text-Nulls':<10} | {'Negative':<10} | {'Min Wert':<10} | {'Max Wert':<10}")
print("-" * 90)

for col_name in kpis_to_check:
    if col_name in df_l4_active.columns:
        # A. Welchen Datentyp hat die Spalte aktuell?
        dtype = dict(df_l4_active.dtypes)[col_name]
        
        # B. Zähle, wie oft das Wort "null" als Text vorkommt
        # (Wir casten zu String, um sicherzugehen, dass wir den Text finden)
        text_null_count = df_l4_active.filter(F.col(col_name).cast("string") == "null").count()
        
        # C. Um Min/Max/Negative zu prüfen, müssen wir versuchen, es als Zahl zu lesen
        # Wir ignorieren hier Fehler (diese werden zu echten NULLs), um nur die Zahlen zu prüfen
        df_numeric = df_l4_active.withColumn("temp_num", F.col(col_name).cast(DoubleType()))
        
        neg_count = df_numeric.filter(F.col("temp_num") < 0).count()
        min_val = df_numeric.agg(F.min("temp_num")).collect()[0][0]
        max_val = df_numeric.agg(F.max("temp_num")).collect()[0][0]
        
        # Ausgabe formatieren
        min_str = f"{min_val:.1f}" if min_val is not None else "None"
        max_str = f"{max_val:.1f}" if max_val is not None else "None"
        
        print(f"{col_name:<25} | {dtype:<10} | {text_null_count:<10} | {neg_count:<10} | {min_str:<10} | {max_str:<10}")
    else:
        print(f"{col_name:<25} | NICHT GEFUNDEN")

# COMMAND ----------

import pyspark.sql.functions as F

# 1. Define "Headcount" (People who need to be converted to hours)
#    Note: We do NOT add OutsourcedHours here, because they are not people.
df_calc = df_clean.withColumn(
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