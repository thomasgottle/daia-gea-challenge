import pandas as pd
import numpy as np
from pathlib import Path
import argparse
import matplotlib.pyplot as plt
from pathlib import Path
import webbrowser

"""
TODO: Change forecasting to layer 2 perspective

Summary of code:
1. Imputed dataset is loaded from folder "01_data/05_imputed"
2. Command line arguments are read and formats are checked
3. Calculate forecasting results (layer 4)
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
# 1. Access data and transform dataset
# ---------------------------------------------------------
CURRENT_FILE = Path(__file__).resolve()
PROJECT_ROOT = CURRENT_FILE.parents[2]
DATA_DIR = PROJECT_ROOT / "01_data"

# Input: The cleaned file (from the previous cleaning step)
input_path = DATA_DIR / "05_imputed" / "gpr_ppr_curated_layer_4_imputed.parquet"

print(f"Loading data from: {input_path}")
df_ready = pd.read_parquet(input_path)

# ---------------------------------------------------------
# 1.1 Active plants (derived from data)
# ---------------------------------------------------------
active_plants = set(
    df_ready["PlantName"]
    .dropna()
    .unique()
)

# ---------------------------------------------------------
# 1.2 Normalize Period column (YYYY/MM -> Year, Month)
# ---------------------------------------------------------

df_ready["Period"] = df_ready["Period"].astype(str)

# Extract year and month from Period (format: YYYY/MM)
df_ready["Period_Year"] = df_ready["Period"].str.slice(0, 4).astype(int)
df_ready["Period_Month"] = df_ready["Period"].str.slice(5, 7).astype(int)

# ---------------------------------------------------------
# 2. Command line arguments
# ---------------------------------------------------------
parser = argparse.ArgumentParser(description="KPI Forecasting for Production Plants")

parser.add_argument("--plant", type=str, required=True)
parser.add_argument("--year", type=int, required=True)
parser.add_argument("--month", type=str, required=True)

args = parser.parse_args()

plant = args.plant
year = args.year
month = args.month.capitalize()

print("Forecast request received:")
print(f"  Plant : {plant}")
print(f"  Year  : {year}")
print(f"  Month : {month}")

# ---------------------------------------------------------
# 2.1. Month validation -> check if month format is correct
# ---------------------------------------------------------
VALID_MONTHS = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December"
]

if month not in VALID_MONTHS:
    raise ValueError(
        f"Invalid month '{args.month}'. "
        "Please provide the month name in English (e.g. 'January', 'February'). "
        f"Allowed values are: {', '.join(VALID_MONTHS)}."
    )

# ---------------------------------------------------------
# 2.2 Year validation -> check if year to be forecasted is in the range of the next two years
# ---------------------------------------------------------
max_year_in_data = df_ready["Period_Year"].max()
max_allowed_year = max_year_in_data + 2

if year > max_allowed_year:
    raise ValueError(
        f"Invalid year {year}. "
        f"Forecasting is only supported up to two years beyond the last available data year. "
        f"Maximum allowed year is {max_allowed_year} "
        f"(dataset ends in {max_year_in_data})."
    )

# ---------------------------------------------------------
# 2.3 Plant validation -> check if plant, for which forecasting is performed, is contained in the dataset
# ---------------------------------------------------------
if plant not in active_plants:
    raise ValueError(
        f"Invalid plant '{plant}'. "
        "The specified plant is not part of the active production plants. "
        "Please provide a valid plant name from the active plant list."
    )

# ---------------------------------------------------------
# 2.4 Check for valid horizon -> Month and Year to be forecasted can't be more away than 2 years (or 24 month) from the last datapoint
# ---------------------------------------------------------

# Filter data for the selected plant
df_plant = (
    df_ready[df_ready["PlantName"] == plant]
    .sort_values(["Period_Year", "Period_Month"])
    .reset_index(drop=True)
)

# Determine last available year and month for this plant
last_year_plant = df_plant["Period_Year"].max()
last_month_plant = (
    df_plant[df_plant["Period_Year"] == last_year_plant]["Period_Month"].max()
)

MONTH_TO_INT = {
    "January": 1, "February": 2, "March": 3, "April": 4,
    "May": 5, "June": 6, "July": 7, "August": 8,
    "September": 9, "October": 10, "November": 11, "December": 12,
}
target_month_int = MONTH_TO_INT[month]

def months_between(y_last, m_last, y_target, m_target):
    """
    Calculates how much month lie between the last recorded datapoint and the datapoint to be forecasted
    
    :param y_last: year of the last datapoint in dataset
    :param m_last: month of the last datapoint in dataset
    :param y_target: year of the datapoint to be forecasted
    :param m_target: month of the datapoint to be forecasted
    """
    return (y_target - y_last) * 12 + (m_target - m_last)


months_ahead = months_between(
    last_year_plant,
    last_month_plant,
    year,
    target_month_int
)

#horizon checks
if months_ahead > 24:
    raise ValueError(
        f"Invalid forecast horizon for plant '{plant}'. "
        f"Last available data is {last_year_plant}-{last_month_plant:02d}. "
        "Forecasting is only allowed up to 24 months beyond the last available month."
    )

if months_ahead <= 0:
    raise ValueError(
        "Forecast target must be after the last available data point "
        f"({last_year_plant}-{last_month_plant:02d})."
    )

# ---------------------------------------------------------
# 3. FORECASTING
# ---------------------------------------------------------
CATEGORY_MAP = {
    "Metadata": {
        "PlantName", "Period_Year", "Period_Month", "VersionType",
        "Currency", "LayerID", "LayerLevel",
        "ProductionArea", "ManufacturingSection", "ReportStatus"
    },
    "Workforce & Attendance": {
        "BookedHours", "FullTimeEquivalents", "TheoreticalAttendance",
        "NormalAttendance", "OwnAttendance", "SickLeaveHours",
        "VacationHours", "OvertimeHours",
        "ShiftToFromOtherDepartment", "HiredPersonnelHours",
        "TemporaryWorkers", "WorkingDays",
        "BudgetedHours", "OutsourcedHours"
    },
    "Cost Structure": {
        "CostCenterCost", "PersonnelCost", "DepreciationCost",
        "EnergyCost", "CostOfWorkforce",
        "CostOfWorkforceFactorized",
        "OutsourcedServicesDirectCost"
    },
    "Production": {"UnitsProduced"},
    "KPIs": {
        "Attendance_h", "EfficiencyOfAttendance_pct",
        "Flexibility_pct", "SickLeave_pct",
        "CostPerBookedHour", "HoursPerUnit"
    },
}

METRIC_CATEGORIES = [
    "Workforce & Attendance",
    "Cost Structure",
    "Production",
]

METRICS = sorted(
    set().union(*(CATEGORY_MAP[c] for c in METRIC_CATEGORIES))
)

KPIS = sorted(CATEGORY_MAP["KPIs"])
METADATA = sorted(CATEGORY_MAP["Metadata"])

# ---------------------------------------------------------
# 3.1 Helping functions
# ---------------------------------------------------------

def compute_monthly_trend(series: pd.Series) -> float:
    """
    Computes linear monthly trend using last 24 values.
    """
    y = series.values
    x = np.arange(len(y))
    slope, _ = np.polyfit(x, y, 1)
    return slope

# ---------------------------------------------------------
# 3.2 Select data for respective production plant
# ---------------------------------------------------------

last_row = df_plant.iloc[-1]
last_year = int(last_row["Period_Year"])
last_month = int(last_row["Period_Month"])

# ---------------------------------------------------------
# 3.3 Perform forecasting for all metrics
# ---------------------------------------------------------

#lamda values can be adjusted
lambda1 = 0.5

forecast_results = {}

for metric in METRICS:

    if metric not in df_plant.columns:
        forecast_results[metric] = np.nan
        continue

    series = df_plant[metric].dropna()

    if len(series) < 24:
        forecast_results[metric] = np.nan
        continue

    # --- Trend (last 24 months)
    last_24 = series.iloc[-24:]
    monthly_trend = compute_monthly_trend(last_24)

    last_value = last_24.iloc[-1]
    trend_forecast = last_value + months_ahead * monthly_trend

    # --- last historic available value for the same calender month
    same_month_series = df_plant[
    (df_plant["Period_Month"] == target_month_int) &
    (
        (df_plant["Period_Year"] < year) |
        (
            (df_plant["Period_Year"] == year) &
            (df_plant["Period_Month"] < target_month_int)
        )
    )
    ][metric]

    if same_month_series.empty:
        seasonal_value = np.nan
    else:
        seasonal_value = same_month_series.iloc[-1]

    # --- Linear combination
    forecast_value = (
        lambda1 * trend_forecast +
        (1 - lambda1) * seasonal_value
        if not np.isnan(seasonal_value)
        else trend_forecast
    )

    forecast_results[metric] = forecast_value

# ---------------------------------------------------------
# 3.4 Collect forecast results
# ---------------------------------------------------------

df_forecast = pd.DataFrame(
    {
        "PlantName": [plant],
        "Period_Year": [year],
        "Period_Month": [target_month_int],
        **forecast_results
    }
)

# ---------------------------------------------------------
# 3.5 Calculate KPIs from forecasted metrics
# ---------------------------------------------------------

df_forecast = df_forecast.copy()

# --- Attendance (hours)
df_forecast["Attendance_h"] = (
    df_forecast["NormalAttendance"]
    + df_forecast["ShiftToFromOtherDepartment"]
    + df_forecast["OvertimeHours"]
    + df_forecast["HiredPersonnelHours"]
)

# --- Sick leave percentage
df_forecast["SickLeave_pct"] = np.where(
    df_forecast["TheoreticalAttendance"] != 0,
    df_forecast["SickLeaveHours"] / (-df_forecast["TheoreticalAttendance"]),
    0.0
)

# --- Efficiency of attendance
df_forecast["EfficiencyOfAttendance_pct"] = np.where(
    df_forecast["Attendance_h"] != 0,
    df_forecast["BookedHours"] / df_forecast["Attendance_h"],
    0.0
)

# --- Flexibility percentage
df_forecast["Flexibility_pct"] = np.where(
    (df_forecast["Attendance_h"] + df_forecast["OutsourcedHours"]) != 0,
    (
        df_forecast["ShiftToFromOtherDepartment"]
        + df_forecast["OvertimeHours"]
        + df_forecast["HiredPersonnelHours"]
        + df_forecast["OutsourcedHours"]
    ) / (df_forecast["Attendance_h"] + df_forecast["OutsourcedHours"]),
    0.0
)

# --- Cost per booked hour
df_forecast["CostPerBookedHour"] = np.where(
    df_forecast["BookedHours"] > 0,
    df_forecast["CostCenterCost"] * 1000 / df_forecast["BookedHours"],
    0.0
)

# --- Hours per unit
df_forecast["HoursPerUnit"] = np.where(
    df_forecast["UnitsProduced"] > 0,
    (
        np.where(df_forecast["BookedHours"] > 0, df_forecast["BookedHours"], 0.0)
        + df_forecast["OutsourcedHours"]
    ) / df_forecast["UnitsProduced"],
    0.0
)

# ---------------------------------------------------------
# 3.6 Add metadata from last available data point
# ---------------------------------------------------------

# Last available real data point for this plant
last_metadata_row = df_plant.iloc[-1]

# Metadata fields to copy (excluding those already set)
metadata_to_copy = CATEGORY_MAP["Metadata"] - {
    "PlantName", "Period_Year", "Period_Month"
}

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