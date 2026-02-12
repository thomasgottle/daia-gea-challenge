import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
from matplotlib.colors import LinearSegmentedColormap

"""
This code file creates a missingness heatmap having the metrics & KPIs on the x-axis
and the list of (first 15) plants on the y-axis.

Aim:
- Visualize missingness of metrics/KPIs per plant
- Annotate missingness values selectively for relevant metrics
"""

# -------------------------------------------------
# 1. Access Data
# -------------------------------------------------

CURRENT_FILE = Path(__file__).resolve()
PROJECT_ROOT = CURRENT_FILE.parents[3]
DATA_DIR = PROJECT_ROOT / "01_data"
file_path = DATA_DIR / "03_curated" / "gpr_ppr_curated_layer_4.parquet"

df_curated = pd.read_parquet(file_path)

# Filter for ACTIVE plants only
df_curated = df_curated[df_curated["PlantStatus"] == "active"].copy()

# -------------------------------------------------
# 2. Variables for missingness analysis
# -------------------------------------------------

analysis_vars = [
    "BookedHours",
    "FullTimeEquivalents",
    "WorkingDays",
    "CostOfWorkforce",
    "BudgetedHours"
]

# -------------------------------------------------
# 3. Missingness calculation
# -------------------------------------------------

df_miss = df_curated[["PlantName"] + analysis_vars].copy()

missingness_by_plant = (
    df_miss
    .groupby("PlantName")[analysis_vars]
    .apply(lambda x: x.isna().mean() * 100)
)
# Keep only first 15 plants for plotting 
missingness_by_plant = missingness_by_plant.head(15)


# -------------------------------------------------
# 4. Plot heatmap with continuous color gradient
# -------------------------------------------------

# Rename specific plant labels only
missingness_by_plant.index = (
    missingness_by_plant.index
    .str.replace("Uzzano S.Lucia - Montoni", "Uzzano S.Lucia", regex=False)
    .str.replace("Uzzano Torricchio - Stiavelli", "Uzzano Torricchio", regex=False)
)

# --- Continuous blue gradient using provided color codes ---
blue_cmap = LinearSegmentedColormap.from_list(
    "custom_blue_gradient",
    [
        "#01015C",  
        "#02028A",
        "#3F3FFC",
        "#8080FD",
        "#BEBEFE"   
    ]
)

plt.figure(figsize=(18, 10))

im = plt.imshow(
    missingness_by_plant.values,
    aspect="auto",
    cmap=blue_cmap,
    vmin=0,
    vmax=100
)

cbar = plt.colorbar(im)
cbar.set_label("Missingness (%)")
cbar.set_ticks([0, 25, 50, 75, 100])

# Axis labels
plt.xticks(
    ticks=np.arange(len(missingness_by_plant.columns)),
    labels=missingness_by_plant.columns,
    rotation=45,
    ha="right",
    fontsize=12
)

plt.yticks(
    ticks=np.arange(len(missingness_by_plant.index)),
    labels=missingness_by_plant.index,
    fontsize=12
)

# -------------------------------------------------
# 5. Annotate selected metrics with adaptive text color
# -------------------------------------------------

annotated_metrics = {
    "BookedHours",
    "FullTimeEquivalents",
    "WorkingDays",
    "BudgetedHours",
    "CostOfWorkforce"
}

for i in range(missingness_by_plant.shape[0]):     
    for j in range(missingness_by_plant.shape[1]):  
        metric_name = missingness_by_plant.columns[j]
        value = missingness_by_plant.iloc[i, j]

        if metric_name in annotated_metrics and value >= 0:
            
            text_color = "white" if value < 55 else "black"

            plt.text(
                j, i,
                f"{value:.1f}%",
                ha="center",
                va="center",
                fontsize=12,
                color=text_color
            )

plt.title("")
plt.xlabel("Metrics / KPIs")
plt.ylabel("Production Plant")

plt.tight_layout()
plt.show()
