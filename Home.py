"""
LLM Bootcamp Project - app shell.

Run with:  streamlit run Home.py

This file is the router. It runs on every page load and owns everything the
pages share: page config, theme CSS, the sidebar navigation (names and icons
come from utils.ui.MODULES) and the API key panel. Each page file renders
only its own content.
"""

import streamlit as st

from utils.styles import apply_theme_css
from utils.ui import HOME_PAGE, MODULES, init_state, render_sidebar_keys

st.set_page_config(
    page_title="LLM Bootcamp",
    page_icon=":material/school:",
    layout="centered",
    initial_sidebar_state="expanded",
)

apply_theme_css()
init_state()

home = st.Page(HOME_PAGE, title="Home", icon=":material/home:", default=True)
module_pages = [
    st.Page(m["page"], title=m["title"], icon=f":material/{m['icon']}:", url_path=m["url"])
    for m in MODULES.values()
]

nav = st.navigation({"": [home], "Modules": module_pages})

st.logo("assets/logo.svg", size="large")
render_sidebar_keys()

nav.run()
