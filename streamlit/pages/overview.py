import streamlit as st
import pandas as pd


# Dataset paths
DATASETS = {
    "Plant": "data/gp_perfman_lab.cur.gpr_dim_plant.csv",
    "Raw": "data/gp_perfman_lab.raw.gpr_ppr_raw.csv",
    "KPIs": "data/gpr_dim_KPIs.csv",
    "Layer 2": "data/layer2_clean.csv",
    "Layer 4": "data/layer4_clean.csv",
}


# Page entrypoint
def main():
    st.title("📄 Overview")
    st.header("Dataset Overview")

    st.markdown(
        "This page provides a quick overview of the available datasets. "
        "Select a dataset from the sidebar to preview their contents."
    )

    # Sidebar dataset selector
    selection = st.sidebar.selectbox(
        "Select dataset",
        list(DATASETS.keys()),
        key="overview_dataset",
    )

    # Load data
    try:
        df = pd.read_csv(DATASETS[selection])
    except Exception as e:
        st.error(f"Error loading dataset: {e}")
        return

    # High-level info
    col1, col2, col3 , col4 = st.columns(4)
    with col1:
        st.metric("Rows", df.shape[0])
    with col2:
        st.metric("Columns", df.shape[1])
    with col3:
        st.metric("Total entries", df.size)
    with col4:
        st.metric("Missing values", int(df.isna().sum().sum()))

    # Dataframe display
    st.subheader(f"{selection} — Overview")
    st.dataframe(df, use_container_width=True, height=500)

    # Column types
    with st.expander("Show column types"):
        schema_df = pd.DataFrame({
            "column": df.columns,
            "dtype": df.dtypes.astype(str),
            "n_unique": [df[c].nunique() for c in df.columns],
            "nulls": [df[c].isna().sum() for c in df.columns],
        })
        st.dataframe(schema_df, use_container_width=True)

    # Basic statistics
    with st.expander("Show basic statistics"):
        st.write(df.describe(include="all"))