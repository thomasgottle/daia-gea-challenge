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
    st.title("⚙️ Settings")
    st.header("App Settings")

    st.markdown(
        "Configure defaults and behavior for the app. "
    )

    # Default dataset selection
    st.subheader("Default dataset")

    options = list(DATASETS.keys())
    current_default = st.session_state.get("default_dataset", options[0])

    default_dataset = st.selectbox(
        "Default dataset shown on the Overview page",
        options,
        index=options.index(current_default) if current_default in options else 0,
        key="settings_default_dataset",
    )

    st.session_state["default_dataset"] = default_dataset

    st.success(f"Current default dataset: **{st.session_state['default_dataset']}**")

    # Behavior toggles and flags
    st.subheader("Display options")
    st.markdown(
        "_For now, the following checkboxes are just placeholders without actual effects._"
    )

    show_stats_by_default = st.checkbox(
        "Show descriptive statistics by default on analysis page",
        value=st.session_state.get("show_stats_by_default", True),
        key="settings_show_stats_by_default",
    )
    st.session_state["show_stats_by_default"] = show_stats_by_default

    compact_tables = st.checkbox(
        "Use compact table layout",
        value=st.session_state.get("compact_tables", False),
        key="settings_compact_tables",
    )
    st.session_state["compact_tables"] = compact_tables

    # Upload custom CSV
    st.subheader("Custom dataset upload (session only)")

    uploaded_file = st.file_uploader(
        "Upload a CSV to use temporarily in this session",
        type=["csv"],
        key="settings_file_uploader",
    )

    if uploaded_file is not None:
        try:
            df = pd.read_csv(uploaded_file)
            st.session_state["custom_dataset_df"] = df
            st.session_state["custom_dataset_name"] = uploaded_file.name
            st.success(f"Uploaded custom dataset: **{uploaded_file.name}**")
            st.dataframe(df.head(50), use_container_width=True, height=300)
        except Exception as e:
            st.error(f"Could not read uploaded file: {e}")
    else:
        if "custom_dataset_df" in st.session_state:
            st.info(
                f"Custom dataset already loaded: "
                f"**{st.session_state.get('custom_dataset_name', 'Unnamed')}**"
            )
        else:
            st.caption("No custom dataset uploaded yet.")

    # Debug visibility of session state (optional)
    st.subheader("Debugging of session state")
    with st.expander("Debug: show session state"):
         st.write(dict(st.session_state))