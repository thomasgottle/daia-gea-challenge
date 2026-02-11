import streamlit as st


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
    st.title("📊 Analytics")
    st.header("Data Analysis")

    st.markdown(
        "< _This page is intended to provide tools to analyze the datasets._ >"
    )

