import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
from pathlib import Path

#-------------------------------------------------
# 1. Access Data
#-------------------------------------------------
CURRENT_PATH = Path(__file__).resolve().parent
structured_path = CURRENT_PATH / "dataset_no_canonical_names.parquet"
df_structured = pd.read_parquet(structured_path)

#-------------------------------------------------
# 2. Plotting of the Data
#-------------------------------------------------

# --- 2.1) Remove budget datapoints

df_structured = df_structured[df_structured["VersionType"] != "Budget"]

# --- 2.2) Visualization of plant name changes ---

plant_renaming_pairs = [
    ("DE Ahaus", "Ahaus"),
    ("Bangalore", "Bangalore-Sep"),
    ("IT Colognola", "Colognola"),
    ("UK Eastleigh", "Eastleigh"),
    ("Galliera", "Galliera Veneta"),
    ("BE Halle", "Halle"),
    ("NZ Hamilton", "Hamilton-Avapac"),
    ("Hamilton", "Hamilton-Milfos"),
    ("US Hudson", "Hudson"),
    ("DE Huerth", "Huerth"),
    ("DE Kitzingen", "Kitzingen"),
    ("IT Peveragno", "Peveragno"),
    ("IT Sala Baganza", "Sala Baganza"),
    ("DK Soeborg", "Soeborg"),
    ("DK Svendborg", "Svendborg"),
    ("Tianjin", "Tianjin-SFT"),
    ("IT Torrebelvicino", "Torrebelvicino"),
    ("IN Vadodara", "Vadodara-FHT"),
    ("IN Vadodara-LPT", "Vadodara-LPT"),
    ("BE Wommelgem", "Wommelgem"),
    ("US York", "York"),
]

timeline_rows = []

for old_name, new_name in plant_renaming_pairs:
    for label, plant in [("Old", old_name), ("New", new_name)]:
        subset = df_structured[df_structured["PlantName"] == plant]

        if not subset.empty:
            timeline_rows.append({
                "PlantPair": f"{old_name} → {new_name}",
                "PlantName": plant,
                "Type": label,
                "Start": subset["PeriodDate"].min(),
                "End": subset["PeriodDate"].max()
            })

timeline_df = pd.DataFrame(timeline_rows)


# --- 2.3) Limit to first 10 plant name pairs ---


top_pairs = timeline_df["PlantPair"].unique()[:10]
timeline_df_plot = timeline_df[timeline_df["PlantPair"].isin(top_pairs)]

# --- 2.4) Plot ---

fig, ax = plt.subplots(figsize=(14, 6))

y_positions = {}
y = 0

# Blue color palette
cmap = plt.cm.Blues
colors = cmap(np.linspace(0.4, 0.8, len(top_pairs)))

for idx, pair in enumerate(top_pairs):
    pair_df = timeline_df_plot[timeline_df_plot["PlantPair"] == pair]
    y_positions[pair] = y
    base_color = colors[idx]

    for _, row in pair_df.iterrows():
        offset = -0.15 if row["Type"] == "Old" else 0.15
        alpha = 0.5 if row["Type"] == "Old" else 0.9

        ax.plot(
            [row["Start"], row["End"]],
            [y + offset, y + offset],
            linewidth=6,
            color=base_color,
            alpha=alpha
        )

        ax.text(
            row["Start"],
            y + offset + 0.05,
            row["PlantName"],
            fontsize=8,
            verticalalignment="bottom"
        )

    y += 1

# --- 2.5) Styling

ax.set_yticks(list(y_positions.values()))
ax.set_yticklabels(list(y_positions.keys()))
ax.set_xlabel("Reporting Period")
ax.set_title("Reporting Timeline of Production Plants with Name Changes (first 10)")
ax.grid(True, axis="x", linestyle="--", alpha=0.4)

plt.tight_layout()
plt.show()