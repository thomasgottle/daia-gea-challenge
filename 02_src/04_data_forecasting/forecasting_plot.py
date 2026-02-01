import pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt



# -------------------------------------------------
# 1. Define paths
# -------------------------------------------------

CURRENT_FILE = Path(__file__).resolve()
PROJECT_ROOT = CURRENT_FILE.parents[2]
DATA_DIR = PROJECT_ROOT / "01_data" / "06_forecast_results"

# -------------------------------------------------
# 2. Load and concatenate monthly forecast files
# -------------------------------------------------

forecast_dfs = []

for month in range(1, 13):
    file_name = f"forecast_Ahaus_2026_{month:02d}.csv"
    file_path = DATA_DIR / file_name

    if not file_path.exists():
        raise FileNotFoundError(f"Missing forecast file: {file_name}")

    df_month = pd.read_csv(file_path)
    df_month["Year"] = 2026
    df_month["Month"] = month

    forecast_dfs.append(df_month)

df_forecast_2026 = pd.concat(forecast_dfs, ignore_index=True)
print(f"Consolidated forecast shape: {df_forecast_2026.shape}")

# -------------------------------------------------
# 3. Datetime column
# -------------------------------------------------

df_forecast_2026["Date"] = pd.to_datetime(
    df_forecast_2026["Year"].astype(str)
    + "-"
    + df_forecast_2026["Month"].astype(str)
    + "-01"
)

df_forecast_2026 = df_forecast_2026.sort_values("Date").reset_index(drop=True)

# -------------------------------------------------
# 4. Metrics & category mapping
# -------------------------------------------------

metrics = [
    "CostPerBookedHour",
    "Sum_VacationHours_L4",
    "Sum_CostCenterCost_L4",
    "Sum_NormalAttendance_L4",
    "Attendance_h",
]

METRIC_TO_CATEGORY = {
    "Attendance_h": "Workforce & Attendance",
    "Sum_NormalAttendance_L4": "Workforce & Attendance",
    "Sum_VacationHours_L4": "Workforce & Attendance",
    "Sum_CostCenterCost_L4": "Cost Structure",
    "CostPerBookedHour": "KPIs",
}

# Safety check
missing_cols = [m for m in metrics if m not in df_forecast_2026.columns]
if missing_cols:
    raise ValueError(f"Missing columns in forecast dataframe: {missing_cols}")

# -------------------------------------------------
# 5. Min–Max scaling
# -------------------------------------------------

df_scaled = df_forecast_2026[["Month"] + metrics].copy()

for col in metrics:
    min_val = df_scaled[col].min()
    max_val = df_scaled[col].max()
    if max_val == min_val:
        df_scaled[col] = 0.0
    else:
        df_scaled[col] = (df_scaled[col] - min_val) / (max_val - min_val)

# -------------------------------------------------
# 6. Plot with variable-specific colors
# -------------------------------------------------

VARIABLE_COLORS = {
    "Attendance_h": "#00008B",
    "Sum_NormalAttendance_L4": "#3B5BDB",
    "Sum_VacationHours_L4": "#8EA2FF",
    "Sum_CostCenterCost_L4": "#D0D6FF",
    "CostPerBookedHour": "#B0B0B0",
}

plt.figure(figsize=(12, 6))

for col in metrics:
    plt.plot(
        df_scaled["Month"],
        df_scaled[col],
        marker="o",
        linewidth=2,
        color=VARIABLE_COLORS[col],
        label=col,
    )
#Normalized Forecast Trends for Plant Ahaus (2026)
plt.xlabel("Months in 2026")
plt.ylabel("Normalized value (Min–Max scaling)")
plt.title("")
plt.xticks(range(1, 13))
plt.grid(True, alpha=0.3)
plt.legend()
plt.tight_layout()
plt.show()

