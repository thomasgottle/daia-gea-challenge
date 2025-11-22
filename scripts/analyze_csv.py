import pandas as pd

#path = "../data/gp_perfman_lab.cur.gpr_dim_plant.csv"
#path = "../data/gp_perfman_lab.raw.gpr_ppr_raw.csv"
#path = "../data/gpr_dim_KPIs.csv"
#path = "../data/layer2_clean.csv"
#path = "../data/layer4_clean.csv"

df = pd.read_csv(path)

#print(df.info())     # summary info

#print(len(df))       # number of rows
#print(df.head())     # first few rows

#print(df.columns)    # list of columns
#print(df.dtypes)     # data types of each column
#print(df.describe()) # statistical summary for numeric columns