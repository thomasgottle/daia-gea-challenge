import streamlit as st
from pages import overview, settings, analytics, home   # Import page callables


# Global page config
st.set_page_config(
    layout="wide",     # full width
)


# Page declarations
home_page = st.Page(
    home.main,
    title="Home",
    icon="🏠",
    url_path="home",
)

overview_page = st.Page(
    overview.main,
    title="Overview",
    icon="📄",
    url_path="overview",
)

analytics_page = st.Page(
    analytics.main,
    title="Analytics",
    icon="📊",
    url_path="Analytics",
)

settings_page = st.Page(
    settings.main,
    title="Settings",
    icon="⚙️",
    url_path="settings",
)


# Navigation structure
nav = st.navigation(
    {
        "Home": [home_page],
        "Main": [overview_page, analytics_page],
        "Admin": [settings_page],
    }
)


# Run the current page
nav.run()