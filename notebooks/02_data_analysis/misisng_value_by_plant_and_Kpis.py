import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from pathlib import Path

# ---------------------------------------------------------
# 1. SETUP & LOAD CLEAN DATA (Layer 4)
# ---------------------------------------------------------
CURRENT_FILE = Path(__file__).resolve()
# Adjust parents based on your folder depth (likely 3)
PROJECT_ROOT = CURRENT_FILE.parents[3]
DATA_DIR = PROJECT_ROOT / "data"

# Define Paths
path_l4_clean = DATA_DIR / "03_curated" / "gpr_ppr_curated_layer_4_clean.parquet"
path_l3 = DATA_DIR / "03_curated" / "gpr_ppr_curated_layer_3.parquet"
path_l2 = DATA_DIR / "03_curated" / "gpr_ppr_curated_layer_2.parquet"

print(f"Loading CLEAN Layer 4 data from: {path_l4_clean}")
df_l4_clean = pd.read_parquet(path_l4_clean)
print(f"Data Loaded. Rows: {len(df_l4_clean)}")

# KPIs to investigate
investigation_kpis = [
    "ContingentWorkforceCost",
    "BudgetedHours",
    "BookedHours",
    "FullTimeEquivalents",
    "WorkingDays"
]

# Filter to only valid columns in the clean dataset
valid_kpis = [c for c in investigation_kpis if c in df_l4_clean.columns]

# =========================================================
# PLOT 1: VALIDATION HEATMAP (Missing Values per Plant)
# =========================================================
print("\n--- Generating Plot 1: Validation Heatmap ---")

# Calculate missingness % per Plant
pdf_heatmap = df_l4_clean.groupby("PlantName")[valid_kpis].apply(lambda x: x.isnull().mean() * 100)

plt.figure(figsize=(16, 15))
sns.heatmap(
    pdf_heatmap,
    annot=True,
    fmt=".0f",
    cmap="YlGnBu",
    cbar_kws={'label': '% Missing'},
    linewidths=.5,
    vmin=0, vmax=100
)
plt.title("Plot 1: Validation - % Missing Values (Active Plants)", fontsize=16, pad=20)
plt.xlabel("KPIs", fontsize=12)
plt.ylabel("Plant Name", fontsize=12)
plt.tight_layout()
plt.show()

# =========================================================
# PLOT 2: NULLITY CORRELATION MATRIX
# =========================================================
print("\n--- Generating Plot 2: Nullity Correlation Matrix ---")

# 1. Create Nullity Matrix (1=Missing, 0=Present)
# We select only the valid KPIs and apply .isnull().astype(int)
nullity_df = df_l4_clean[valid_kpis].isnull().astype(int)

# 2. Calculate Correlation
# Note: If a column has 0 missing values (like imputed BookedHours),
# variance is 0, so correlation will be NaN (White in plot). This is expected.
corr_matrix = nullity_df.corr()

# 3. Plot
plt.figure(figsize=(10, 8))
sns.heatmap(
    corr_matrix,
    annot=True,
    cmap="RdBu_r",  # Red = High Correlation (Missing together)
    center=0,
    fmt=".2f",
    vmin=-1, vmax=1
)
plt.title("Plot 2: Nullity Correlation (Which KPIs go missing together?)", fontsize=16, pad=20)
plt.tight_layout()
plt.show()

# =========================================================
# PLOT 3: CROSS-LAYER COMPARISON
# =========================================================
print("\n--- Generating Plot 3: Cross-Layer Comparison ---")

# Define Dictionary of Files to Loop Through
layers_map = {
    "Layer 2": path_l2,
    "Layer 3": path_l3,
    "Layer 4 (Clean)": path_l4_clean
}

all_results = []

for layer_name, file_path in layers_map.items():
    if not file_path.exists():
        print(f"Skipping {layer_name} (File not found)")
        continue

    print(f"Processing {layer_name}...")
    df_temp = pd.read_parquet(file_path)

    # Check Active vs Inactive
    for status in ["active", "inactive"]:
        # Handle cases where 'PlantStatus' might not exist in older layers
        if "PlantStatus" in df_temp.columns:
            df_status = df_temp[df_temp["PlantStatus"] == status]
        else:
            df_status = df_temp  # Fallback

        row_count = len(df_status)

        if row_count > 0:
            current_layer_kpis = [c for c in investigation_kpis if c in df_status.columns]

            # Calculate % missing
            missing_series = df_status[current_layer_kpis].isnull().sum() / row_count * 100

            for kpi, percent in missing_series.items():
                all_results.append({
                    "Status": status,
                    "Layer": layer_name,
                    "KPI": kpi,
                    "MissingPercent": percent
                })

# Convert to DataFrame and Plot
if all_results:
    pdf_comparison = pd.DataFrame(all_results)

    g = sns.catplot(
        data=pdf_comparison, kind="bar",
        x="MissingPercent", y="KPI", hue="Layer", col="Status",
        palette="viridis", height=8, aspect=1.2,
        edgecolor="black"
    )

    # Add labels to bars
    for ax in g.axes.flat:
        for p in ax.patches:
            width = p.get_width()
            if width > 0:
                ax.text(
                    width + 1,
                    p.get_y() + p.get_height() / 2,
                    f'{width:.1f}%',
                    va='center',
                    fontsize=9, color='black'
                )

    g.set_axis_labels("Percentage Missing (%)", "KPI Name")
    g.set(xlim=(0, 115))
    plt.subplots_adjust(top=0.9)
    g.fig.suptitle('Plot 3: Data Quality Evolution Across Layers', fontsize=16)
    plt.show()
else:
    print("No data found for Plot 3.")