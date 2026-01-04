# Databricks notebook source
#-------------------------------------------------
# 0. Setup
#-------------------------------------------------

import pandas as pd

#-------------------------------------------------
# 1. Access Data
#-------------------------------------------------

df = spark.read.table("gp_perfman_lab.con.gpr_ppr_layer2_enriched")

#-------------------------------------------------
# 2. Preprocessing & Transformation
#-------------------------------------------------

# Validating data format and type
COLUMN_RULES = {
   "HoursPerShift":      {"type": "numeric", "allow_negative": False, "required": True},
   "FTEs":            {"type": "numeric", "allow_negative": False, "required": True},
   "VacationHours":   {"type": "numeric", "allow_negative": True, "required": False},
   "SickHours":           {"type": "numeric", "allow_negative": True,  "required": False},
   "ShiftedHours":           {"type": "numeric", "allow_negative": True,  "required": False},
   "OvertimeHours":           {"type": "numeric", "allow_negative": True,  "required": False},
   "ContingentHours":           {"type": "numeric", "allow_negative": False,  "required": False},
   "BookedHours":           {"type": "numeric", "allow_negative": False,  "required": False},
   "PrePlannedHours":           {"type": "numeric", "allow_negative": False,  "required": False},
   "PrePlannedHours+1":           {"type": "numeric", "allow_negative": False,  "required": False},
   "PrePlannedHours+2":           {"type": "numeric", "allow_negative": False,  "required": False},
   "PrePlannedHours+3":           {"type": "numeric", "allow_negative": False,  "required": False},
   "PrePlannedHours+4":           {"type": "numeric", "allow_negative": False,  "required": False},
   "PrePlannedHours+5":           {"type": "numeric", "allow_negative": False,  "required": False},
   "PrePlannedHours+6":           {"type": "numeric", "allow_negative": False,  "required": False},
   "PlannedHours+1":           {"type": "numeric", "allow_negative": False,  "required": False},
   "PlannedHours+2":           {"type": "numeric", "allow_negative": False,  "required": False},
   "PlannedHours+3":           {"type": "numeric", "allow_negative": False,  "required": False},
   "PlannedHours+4":           {"type": "numeric", "allow_negative": False,  "required": False},
   "PlannedHours+5":           {"type": "numeric", "allow_negative": False,  "required": False},
   "PlannedHours+6":           {"type": "numeric", "allow_negative": False,  "required": False},
   "BudgetedHours":           {"type": "numeric", "allow_negative": False,  "required": False},
   "MaximizedHours":           {"type": "numeric", "allow_negative": False,  "required": False},
   "OutsourcedHours":           {"type": "numeric", "allow_negative": False,  "required": False},
   "CostCenterCost":           {"type": "numeric", "allow_negative": False,  "required": True},
   "CostAb":           {"type": "numeric", "allow_negative": False,  "required": False},
   "ProducedUnits":           {"type": "numeric", "allow_negative": False,  "required": False},
   "OnTimeUnits":           {"type": "numeric", "allow_negative": False,  "required": False}


}
def validate_dataframe(df:df, rules: dict) -> pd.DataFrame:
   errors = []  # will store dicts of {column, index, error_message}
   # 1. Check that all required columns exist
   for col, rule in rules.items():
       if rule.get("required", False) and col not in df.columns:
           errors.append({
               "column": col,
               "index": None,
               "error_message": "Required column is missing"
           })
   # 2. For each column present, check its rules
   for col, rule in rules.items():
       if col not in df.columns:
           continue  # skip columns that are not present (we already flagged missing if required)
       col_data = df[col]
       # TYPE CHECK
       expected_type = rule.get("type")
       if expected_type == "numeric":
           # Check if the column is numeric
           if not pd.api.types.is_numeric_dtype(col_data):
               # entire column fails type check
               errors.append({
                   "column": col,
                   "index": None,
                   "error_message": "Column is not numeric"
               })
           else:
               # If numeric, check negative constraint
               if rule.get("allow_negative") is False:
                   negative_mask = col_data < 0
                   for row_index in df[negative_mask].index:
                       errors.append({
                           "column": col,
                           "index": row_index,
                           "error_message": f"Value {df.at[row_index, col]} is negative"
                       })
       elif expected_type == "string":
           # Check if the column is string/object dtype
           if not pd.api.types.is_string_dtype(col_data):
               errors.append({
                   "column": col,
                   "index": None,
                   "error_message": "Column is not a string dtype"
               })
       elif expected_type == "date":
           # Attempt to convert to datetime; if fails, it raises errors
           # You might prefer a more fine-grained approach
           # But for demonstration:
           try:
               pd.to_datetime(col_data.dropna(), errors="raise")
           except (ValueError, TypeError) as e:
               errors.append({
                   "column": col,
                   "index": None,
                   "error_message": f"Date conversion error: {e}"
               })
       # REQUIRED CHECK (row-level if you need to ensure no NaNs)
       if rule.get("required", False):
           # For each row, if it is NaN or empty, that's an error
           missing_mask = col_data.isnull()
           for row_index in df[missing_mask].index:
               errors.append({
                   "column": col,
                   "index": row_index,
                   "error_message": "Required value is missing (NaN or blank)"
               })
   # Convert errors list to a DataFrame
   errors_df = pd.DataFrame(errors, columns=["column", "index", "error_message"])
   return errors_df

# errors_df = validate_dataframe(df, COLUMN_RULES)
#display(errors_df)

#-------------------------------------------------
# 3. Save Data
#-------------------------------------------------
