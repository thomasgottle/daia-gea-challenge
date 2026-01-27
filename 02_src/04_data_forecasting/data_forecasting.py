import pandas as pd
import numpy as np
from pathlib import Path
import argparse
import webbrowser

"""
TODO: Change forecasting to layer 2 perspective

Summary of code:
1. Imputed dataset is loaded from folder "01_data/05_imputed"
2. Command line arguments are read and formats are checked
3. Calculate forecasting results (layer 2)
   - forecast values are calculated for the metrics
   - forecasted value = lambda * trend_value + (1 - lambda) * seasonal_value
   - future KPIs are calculated based on forecasted metrics
   - metadata information is added
4. Forecasting results are made consumer ready
   - output columns are ordered
   - CSV-file is exported
   - forecasted values are shown in HTML format

=> file can be run by command:
python 02_src/04_data_forecasting/data_forecasting.py --plant <name_of_plant> --year <year> --month <month> 
"""

# ---------------------------------------------------------
# 1. Access data and prepare dataset (Layer 2, imputed)
# ---------------------------------------------------------
CURRENT_FILE = Path(__file__).resolve()
PROJECT_ROOT = CURRENT_FILE.parents[2]
DATA_DIR = PROJECT_ROOT / "01_data"

input_path = DATA_DIR / "05_imputed" / "gpr_ppr_layer_2_imputed.parquet"
print(f"Loading data from: {input_path}")

df_ready = pd.read_parquet(input_path)

# Ensure datetime alignment (single source of truth)
df_ready["PeriodDate"] = pd.to_datetime(df_ready["PeriodDate"])
df_ready["Period_Year"] = df_ready["PeriodDate"].dt.year
df_ready["Period_Month"] = df_ready["PeriodDate"].dt.month

# Active plants
active_plants = set(df_ready["PlantName"].dropna().unique())

# ---------------------------------------------------------
# 2. Command line arguments & validation
# ---------------------------------------------------------
parser = argparse.ArgumentParser(description="Plant-level KPI Forecasting (Layer 2)")
parser.add_argument("--plant", type=str, required=True)
parser.add_argument("--year", type=int, required=True)
parser.add_argument("--month", type=str, required=True)

args = parser.parse_args()

plant = args.plant
year = args.year
month = args.month.capitalize()

MONTH_TO_INT = {
    "January": 1, "February": 2, "March": 3, "April": 4,
    "May": 5, "June": 6, "July": 7, "August": 8,
    "September": 9, "October": 10, "November": 11, "December": 12,
}

if month not in MONTH_TO_INT:
    raise ValueError("Month must be full English name (e.g. January).")

if plant not in active_plants:
    raise ValueError(f"Plant '{plant}' not found in Layer-2 dataset.")

target_month_int = MONTH_TO_INT[month]

max_year_in_data = df_ready["Period_Year"].max()
if year > max_year_in_data + 2:
    raise ValueError("Forecasting limited to two years beyond last available data.")

# Select plant history
df_plant = (
    df_ready[df_ready["PlantName"] == plant]
    .sort_values(["Period_Year", "Period_Month"])
    .reset_index(drop=True)
)

last_year = int(df_plant["Period_Year"].max())
last_month = int(
    df_plant[df_plant["Period_Year"] == last_year]["Period_Month"].max()
)

def months_between(y_last, m_last, y_target, m_target):
    return (y_target - y_last) * 12 + (m_target - m_last)

months_ahead = months_between(last_year, last_month, year, target_month_int)

if months_ahead <= 0 or months_ahead > 24:
    raise ValueError(
        f"Invalid forecast horizon. Last data: {last_year}-{last_month:02d}. "
        "Allowed: 1–24 months ahead."
    )

# ---------------------------------------------------------
# 3. Forecasting
# ---------------------------------------------------------
CATEGORY_MAP = {
    "Metadata": {
        "PlantName",
        "Period_Year",
        "Period_Month",
        "Currency",
        "ProductionArea",
        "PlantStatus"
    },

    "Workforce & Attendance": {
        "Sum_BookedHours_L4",
        "Max_FTE_L4",
        "Sum_TheoreticalAttendance_L4",
        "Sum_NormalAttendance_L4",
        "Sum_OwnAttendance_L4",
        "Sum_SickLeaveHours_L4",
        "Sum_VacationHours_L4",
        "Sum_OvertimeHours_L4",
        "Sum_ShiftToFromOtherDepartment_L4",
        "Sum_HiredPersonnelHours_L4",
        "Sum_TemporaryWorkers_L4",
        "Avg_WorkingDays_L4",
        "Sum_OutsourcedHours_L4"
    },

    "Cost Structure": {
        "Sum_CostCenterCost_L4",
        "Sum_PersonnelCost_L4",
        "Sum_DepreciationCost_L4",
        "Sum_EnergyCost_L4",
        "Sum_CostOfWorkforce_L4",
        "Sum_CostOfWorkforceFactorized_L4",
        "Sum_OutsourcedServicesDirectCost_L4"
    },

    "Production": {
        "Sum_UnitsProduced_L4"
    },

    "KPIs": {
        "Attendance_h",
        "EfficiencyOfAttendance_pct",
        "Flexibility_pct",
        "SickLeave_pct",
        "CostPerBookedHour",
        "HoursPerUnit"
    },
}


METRIC_CATEGORIES = ["Workforce & Attendance", "Cost Structure", "Production"]
METRICS = sorted(set().union(*(CATEGORY_MAP[c] for c in METRIC_CATEGORIES)))
KPIS = sorted(CATEGORY_MAP["KPIs"])
METADATA = sorted(CATEGORY_MAP["Metadata"])

def compute_monthly_trend(series: pd.Series) -> float:
    y = series.values
    x = np.arange(len(y))
    slope, _ = np.polyfit(x, y, 1)
    return slope

lambda1 = 0.5
forecast_results = {}

for metric in METRICS:
    if metric not in df_plant.columns:
        forecast_results[metric] = np.nan
        continue

    series = df_plant[metric].dropna()
    if len(series) < 12:
        forecast_results[metric] = np.nan
        continue

    last_12 = series.iloc[-12:]
    trend = compute_monthly_trend(last_12)
    trend_forecast = last_12.iloc[-1] + months_ahead * trend

    same_month_hist = df_plant[
        (df_plant["Period_Month"] == target_month_int) &
        (df_plant["Period_Year"] < year)
    ][metric]

    seasonal = same_month_hist.iloc[-1] if not same_month_hist.empty else np.nan

    forecast_results[metric] = (
        lambda1 * trend_forecast + (1 - lambda1) * seasonal
        if not np.isnan(seasonal)
        else trend_forecast
    )

df_forecast = pd.DataFrame({
    "PlantName": [plant],
    "Period_Year": [year],
    "Period_Month": [target_month_int],
    **forecast_results
})

# ---------------------------------------------------------
# 3.6 KPI recalculation on Layer 2 (using aggregated column names)
# ---------------------------------------------------------

# Attendance (hours)
df_forecast["Attendance_h"] = (
    df_forecast["Sum_NormalAttendance_L4"]
    + df_forecast["Sum_ShiftToFromOtherDepartment_L4"]
    + df_forecast["Sum_OvertimeHours_L4"]
    + df_forecast["Sum_HiredPersonnelHours_L4"]
)

# Sick Leave (%)
df_forecast["SickLeave_pct"] = np.where(
    df_forecast["Sum_TheoreticalAttendance_L4"] > 0,
    df_forecast["Sum_SickLeaveHours_L4"]
    / df_forecast["Sum_TheoreticalAttendance_L4"],
    np.nan
)

# Efficiency of Attendance (%)
df_forecast["EfficiencyOfAttendance_pct"] = np.where(
    df_forecast["Attendance_h"] > 0,
    df_forecast["Sum_BookedHours_L4"]
    / df_forecast["Attendance_h"],
    np.nan
)

# Flexibility (%)
numerator = (
    df_forecast["Sum_ShiftToFromOtherDepartment_L4"]
    + df_forecast["Sum_OvertimeHours_L4"]
    + df_forecast["Sum_HiredPersonnelHours_L4"]
    + df_forecast["Sum_OutsourcedHours_L4"]
)

denominator = (
    df_forecast["Attendance_h"]
    + df_forecast["Sum_OutsourcedHours_L4"]
)

df_forecast["Flexibility_pct"] = np.where(
    denominator > 0,
    numerator / denominator,
    np.nan
)

# Cost per Booked Hour
df_forecast["CostPerBookedHour"] = np.where(
    df_forecast["Sum_BookedHours_L4"] > 0,
    df_forecast["Sum_CostCenterCost_L4"] * 1000
    / df_forecast["Sum_BookedHours_L4"],
    np.nan
)

# Hours per Unit
df_forecast["HoursPerUnit"] = np.where(
    df_forecast["Sum_UnitsProduced_L4"] > 0,
    (
        df_forecast["Sum_BookedHours_L4"]
        + df_forecast["Sum_OutsourcedHours_L4"]
    ) / df_forecast["Sum_UnitsProduced_L4"],
    np.nan
)

# ---------------------------------------------------------
# 3.7 Add metadata from last observed Layer-2 datapoint
# ---------------------------------------------------------

# Last available real data point for this plant
last_metadata_row = df_plant.iloc[-1]

# Metadata fields to copy (exclude those already set explicitly)
metadata_to_copy = CATEGORY_MAP["Metadata"] - {
    "PlantName", "Period_Year", "Period_Month"
}

# Copy metadata values
for col in metadata_to_copy:
    df_forecast[col] = last_metadata_row.get(col, np.nan)


# ---------------------------------------------------------
# 4. Make output consumer ready
# ---------------------------------------------------------

# --- 4.1) Order output columns ---

ordered_columns = (
    ["PlantName", "Period_Year", "Period_Month"]
    + sorted(metadata_to_copy)
    + METRICS
    + KPIS
)

ordered_columns = [c for c in ordered_columns if c in df_forecast.columns]
df_forecast = df_forecast[ordered_columns]

# --- 4.2) export forecast results ---

output_dir = DATA_DIR / "06_forecast_results" 
output_dir.mkdir(parents=True, exist_ok=True)

output_file = (
    output_dir
    / f"forecast_{plant}_{year}_{target_month_int:02d}.csv"
)

df_forecast.to_csv(output_file, index=False)

print(f"\nForecast results exported to:\n{output_file}")

# --- 4.3) Export forecast results as HTML (scrollable report) ---
CATEGORY_STYLES = {
    "Metadata": {
        "color": "#B0B0B0",  # grau
        "text_color": "black",
        "index": 1,
    },
    "Workforce & Attendance": {
        "color": "#00008B",  # dunkelblau
        "text_color": "white",
        "index": 2,
    },
    "Cost Structure": {
        "color": "#3B5BDB",  # mittelblau
        "text_color": "white",
        "index": 3,
    },
    "Production": {
        "color": "#8EA2FF",  # hellblau
        "text_color": "black",
        "index": 4,
    },
    "KPIs": {
        "color": "#D0D6FF",  # sehr hellblau
        "text_color": "black",
        "index": 5,
    },
}

html_blocks = []

title = f"<h1>Forecast Results – {plant} – {month} {year}</h1>"
html_blocks.append(title)

for category, columns in CATEGORY_MAP.items():

    existing_cols = [c for c in columns if c in df_forecast.columns]
    if not existing_cols:
        continue

    style = CATEGORY_STYLES.get(category, {})
    bg_color = style.get("color", "#FFFFFF")
    text_color = style.get("text_color", "black")
    idx = style.get("index", "")

    df_cat = (
        df_forecast[existing_cols]
        .copy()
        .round(2)
    )

    df_cat.index = [""]

    header_html = f"""
    <h2 style="margin-top:40px;">
        {idx}. {category}
    </h2>
    """

    table_html = (
        df_cat
        .style
        .set_table_styles([
            {
                "selector": "th",
                "props": [
                    ("background-color", bg_color),
                    ("color", text_color),
                    ("font-weight", "bold"),
                    ("text-align", "center"),
                ],
            },
            {
                "selector": "td",
                "props": [
                    ("text-align", "center"),
                ],
            },
        ])
        .hide(axis="index")
        .to_html()
    )

    html_blocks.append(header_html)
    html_blocks.append(table_html)

# ---------------------------------------------------------
# Write HTML file
# ---------------------------------------------------------

html_output_dir = DATA_DIR / "06_forecast_results"
html_output_dir.mkdir(parents=True, exist_ok=True)

html_file = html_output_dir / f"forecast_{plant}_{year}_{target_month_int:02d}.html"

html_content = f"""
<html>
<head>
<meta charset="utf-8">
<title>Forecast Results</title>
<style>
    body {{
        font-family: Arial, sans-serif;
        margin: 40px;
    }}
    table {{
        border-collapse: collapse;
        margin-bottom: 30px;
        width: 100%;
    }}
    th, td {{
        border: 1px solid #ccc;
        padding: 8px;
    }}
</style>
</head>
<body>
{''.join(html_blocks)}
</body>
</html>
"""

html_file.write_text(html_content, encoding="utf-8")

storage_dir_rel = Path("01_data") / "06_forecast_results"

print(
    f"\nForecast results HTML created:\n{html_file}"
    f"\nStored in folder (from repository root):\n{storage_dir_rel}"
)

# Open automatically in browser
webbrowser.open(html_file.as_uri())