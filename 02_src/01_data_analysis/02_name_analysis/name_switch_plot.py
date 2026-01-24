import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

"""
Reporting Timeline of Production Plants with Name Changes (first 10)

Code creates a plot showing the exact timing of the name transition for a major proportion of the plants 
using the first 10 plants of this proportion
"""
# -------------------------------------------------
# 1. Access Data
# -------------------------------------------------
CURRENT_PATH = Path(__file__).resolve().parent
structured_path = CURRENT_PATH / "dataset_no_canonical_names.parquet"
df_structured = pd.read_parquet(structured_path)

# -------------------------------------------------
# 2. Preprocessing
# -------------------------------------------------

# Remove budget datapoints
df_structured = df_structured[df_structured["VersionType"] != "Budget"].copy()

# Ensure datetime
df_structured["PeriodDate"] = pd.to_datetime(df_structured["PeriodDate"])

# -------------------------------------------------
# 3. Plant renaming pairs
# -------------------------------------------------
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

# -------------------------------------------------
# 4. Limit to first 10 pairs
# -------------------------------------------------
top_pairs = timeline_df["PlantPair"].unique()[:10]
timeline_df_plot = timeline_df[timeline_df["PlantPair"].isin(top_pairs)].copy()

# -------------------------------------------------
# 5. Plot
# -------------------------------------------------

fig, ax = plt.subplots(figsize=(14, 6))

# Fixed colors as requested
COLOR_NEW = "#3F3FFC"   # left bars
COLOR_OLD = "#BEBEFE"   # right bars

y_positions = {}
y = 0

for pair in top_pairs:
    pair_df = timeline_df_plot[timeline_df_plot["PlantPair"] == pair]
    y_positions[pair] = y

    for _, row in pair_df.iterrows():
        offset = -0.15 if row["Type"] == "Old" else 0.15
        color = COLOR_OLD if row["Type"] == "Old" else COLOR_NEW

        ax.plot(
            [row["Start"], row["End"]],
            [y + offset, y + offset],
            linewidth=6,
            color=color,
            solid_capstyle="butt"
        )

        ax.text(
            row["Start"],
            y + offset + 0.05,
            row["PlantName"],
            fontsize=8,
            verticalalignment="bottom"
        )

    y += 1

# -------------------------------------------------
# 6. Name-change cut-off line
# -------------------------------------------------
cutoff_line_date = pd.Timestamp("2022-01-15")

ax.axvline(
    cutoff_line_date,
    color="red",
    linestyle="--",
    linewidth=2,
    alpha=0.9,
    label="Name change (01.01.2022)"
)

# -------------------------------------------------
# 7. Styling
# -------------------------------------------------
ax.set_yticks(list(y_positions.values()))
ax.set_yticklabels(list(y_positions.keys()))
ax.set_xlabel("Reporting Period")
ax.set_title("")
ax.grid(True, axis="x", linestyle="--", alpha=0.4)

ax.legend(loc="upper left")

plt.tight_layout()
plt.show()
