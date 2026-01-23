import pandas as pd
import numpy as np
from pathlib import Path
import argparse

"""
Data forecasting
=> file can be run by command:
python 02_src/03_data_forecasting/data_forecasting.py --plant <name_of_plant> --year <year> --month <month> 

ToDo: Plotten it matplotlib => Tabelle
- nur metriken forecasten, aber nicht die KPIs. KPIs dann aus den Metriken berechnen.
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
# Ensure Period is string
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
# 2.4 Plant-specific forecast horizon validation (month-level)
# ---------------------------------------------------------

# Filter data for the selected plant
df_plant = df_ready[df_ready["PlantName"] == plant]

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

metrics = [
    # 1) Workforce and attendance
    "BookedHours",
    "FullTimeEquivalents",
    "TheoreticalAttendance",
    "NormalAttendance",
    "OwnAttendance",
    "SickLeaveHours",
    "VacationHours",
    "OvertimeHours",
    "ShiftToFromOtherDepartment",
    "HiredPersonnelHours",
    "TemporaryWorkers",
    "WorkingDays",
    "BudgetedHours",
    "OutsourcedHours",

    # 2) Cost structure
    "CostCenterCost",
    "PersonnelCost",
    "DepreciationCost",
    "EnergyCost",
    "CostOfWorkforce",
    "CostOfWorkforceFactorized",
    "OutsourcedServicesDirectCost",

    # 3) Production related
    "UnitsProduced",

]

kpis = [
    "Attendance_h",
    "EfficiencyOfAttendance_pct",
    "Flexibility_pct",
    "SickLeave_pct",
    "CostPerBookedHour",
    "HoursPerUnit",
]

metadata = [
    "RecordID",
    "DatabaseKey",
    "Year",
    "Period",
    "VersionType",
    "PlantName",
    "LayerID",
    "LayerLevel",
    "Currency",
    "Level2ID",
    "Level3ID",
    "Level4ID",
    "Level4Code",
    "Level3Code",
    "Level2Code",
    "LayerKey",
    "ProductionArea",
    "ManufacturingSection",
    "ReportStatus",
]

# ---------------------------------------------------------
# 3.1 Helping functions
# ---------------------------------------------------------

MONTH_TO_INT = {
    "January": 1, "February": 2, "March": 3, "April": 4,
    "May": 5, "June": 6, "July": 7, "August": 8,
    "September": 9, "October": 10, "November": 11, "December": 12,
}

target_month_int = MONTH_TO_INT[month]


def months_between(y_last, m_last, y_target, m_target):
    return (y_target - y_last) * 12 + (m_target - m_last)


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

df_plant = (
    df_ready[df_ready["PlantName"] == plant]
    .sort_values(["Period_Year", "Period_Month"])
    .reset_index(drop=True)
)

last_row = df_plant.iloc[-1]
last_year = int(last_row["Period_Year"])
last_month = int(last_row["Period_Month"])

# ---------------------------------------------------------
# 3.3 Determine last available datapoint
# ---------------------------------------------------------

months_ahead = months_between(
    last_year,
    last_month,
    year,
    target_month_int
)

if months_ahead <= 0:
    raise ValueError(
        "Forecast target must be after the last available data point."
    )

# ---------------------------------------------------------
# 3.4 Perform forecasting for all KPIs
# ---------------------------------------------------------

#lamda values can be adjusted
lambda1 = 0.5

forecast_results = {}

for metric in metrics:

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

    # --- Same month last year
    same_month_last_year = df_plant[
        (df_plant["Period_Year"] == year - 1) &
        (df_plant["Period_Month"] == target_month_int)
    ][metric]

    if same_month_last_year.empty:
        seasonal_value = np.nan
    else:
        seasonal_value = same_month_last_year.iloc[0]

    # --- Linear combination
    forecast_value = (
        lambda1 * trend_forecast +
        (1 - lambda1) * seasonal_value
        if not np.isnan(seasonal_value)
        else trend_forecast
    )

    forecast_results[metric] = forecast_value

# ---------------------------------------------------------
# 3.5 Collect forecast results
# ---------------------------------------------------------

df_forecast = pd.DataFrame(
    {
        "PlantName": [plant],
        "Period_Year": [year],
        "Period_Month": [target_month_int],
        **forecast_results
    }
)

print("\nForecast result:")
print(df_forecast.T)



