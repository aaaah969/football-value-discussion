"""Football player market value – Streamlit app entry point (navigation only).

Run from the repo root:  streamlit run app/streamlit_app.py
This discussion repo keeps only the iteration-3 page, "Fair value check"; its logic lives in the tested modules
fair_value.py and fv_charts.py.
"""
from pathlib import Path

import streamlit as st

PAGES = Path(__file__).resolve().parent / "app_pages"

st.set_page_config(page_icon=":material/sports_soccer:", layout="wide")

# One page: Fair value check (iteration-3 model, saved 2026 predictions).
page = st.navigation([
    st.Page(PAGES / "fair_value_check.py", title="Fair value check", icon=":material/balance:",
            default=True),
], position="top")
page.run()
