"""
Shared CSS for the LLM Bootcamp app.

Colors, font and radii come from .streamlit/config.toml. This file only adds
what the theme can't express: page headers, status pills, module cards,
prompt chips, key status rows and the Deep agent side panel.

The app shell (Home.py) calls apply_theme_css() once per run, so individual
pages never need to.
"""

import streamlit as st

# Google-style palette: main, tint (backgrounds), dark (text on tint)
PALETTE = {
    "blue":   {"main": "#1A73E8", "tint": "#E8F0FE", "dark": "#1967D2"},
    "green":  {"main": "#1E8E3E", "tint": "#E6F4EA", "dark": "#137333"},
    "yellow": {"main": "#F9AB00", "tint": "#FEF7E0", "dark": "#B06000"},
    "red":    {"main": "#D93025", "tint": "#FCE8E6", "dark": "#C5221F"},
    "purple": {"main": "#9334E6", "tint": "#F3E8FD", "dark": "#8430CE"},
}

_THEME_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Rounded:opsz,wght,FILL,GRAD@20..48,400,0..1,0&display=block');

.msr {
    font-family: 'Material Symbols Rounded';
    font-weight: normal; font-style: normal; line-height: 1;
    letter-spacing: normal; text-transform: none; white-space: nowrap;
    direction: ltr; -webkit-font-smoothing: antialiased;
    font-feature-settings: 'liga';
    font-variation-settings: 'FILL' 0, 'wght' 400, 'GRAD' 0, 'opsz' 24;
}

#MainMenu, footer { visibility: hidden; }
[data-testid="stHeader"] { background: transparent !important; box-shadow: none !important; }
[data-testid="stAppDeployButton"] { display: none !important; }
[data-testid="stSidebarCollapsedControl"], [data-testid="collapsedControl"] { visibility: visible !important; }

.block-container { padding-top: 2.25rem !important; padding-bottom: 2rem !important; }

/* ---------- Sidebar ---------- */
[data-testid="stSidebar"] { border-right: 1px solid #DADCE0; }
[data-testid="stSidebarNav"] a { border-radius: 999px !important; }
[data-testid="stSidebarNav"] a[aria-current="page"] { background: #E8F0FE !important; }
[data-testid="stSidebarNav"] a[aria-current="page"] span { color: #1967D2 !important; font-weight: 500 !important; }
.sb-label {
    font-size: 0.72rem; font-weight: 500; letter-spacing: 0.06em; text-transform: uppercase;
    color: #5F6368; margin: 0.5rem 0 0.35rem 0.15rem;
}
.key-row { display: flex; align-items: center; gap: 0.5rem; font-size: 0.88rem; color: #202124; min-height: 2rem; }
.key-dot { width: 9px; height: 9px; border-radius: 50%; flex: none; }
.key-state { font-size: 0.74rem; color: #5F6368; }

/* ---------- Page header ---------- */
.ph { display: flex; align-items: center; gap: 0.9rem; margin-bottom: 1.1rem; }
.ph-icon {
    width: 44px; height: 44px; border-radius: 12px; flex: none;
    display: flex; align-items: center; justify-content: center;
}
.ph-icon .msr { font-size: 26px; }
.ph-text { flex: 1; min-width: 0; }
.ph-title { font-size: 1.45rem; font-weight: 500; color: #202124; line-height: 1.25; }
.ph-sub { font-size: 0.9rem; color: #5F6368; margin-top: 0.1rem; }

/* ---------- Status pills ---------- */
.pill {
    display: inline-flex; align-items: center; gap: 0.3rem; white-space: nowrap;
    border-radius: 999px; padding: 0.18rem 0.65rem; font-size: 0.75rem; font-weight: 500;
}
.pill .msr { font-size: 15px; }
.pill-ok   { background: #E6F4EA; color: #137333; }
.pill-warn { background: #FEF7E0; color: #B06000; }
.pill-err  { background: #FCE8E6; color: #C5221F; }
.pill-info { background: #E8F0FE; color: #1967D2; }

/* ---------- Home ---------- */
.hero-title { font-size: 2rem; font-weight: 500; color: #202124; letter-spacing: -0.01em; line-height: 1.2; }
.hero-sub { font-size: 1rem; color: #5F6368; margin: 0.4rem 0 1.5rem; max-width: 560px; line-height: 1.55; }
.hero-dots { display: flex; gap: 6px; margin-bottom: 0.9rem; }
.hero-dots span { width: 10px; height: 10px; border-radius: 50%; }
.mod { display: flex; align-items: center; gap: 0.9rem; }
.mod-icon {
    width: 40px; height: 40px; border-radius: 11px; flex: none;
    display: flex; align-items: center; justify-content: center;
}
.mod-icon .msr { font-size: 23px; }
.mod-title { font-size: 1rem; font-weight: 500; color: #202124; }
.mod-desc { font-size: 0.84rem; color: #5F6368; line-height: 1.45; margin-top: 0.1rem; }
.mod-meta { margin-top: 0.4rem; display: flex; gap: 0.35rem; flex-wrap: wrap; }
.callout {
    display: flex; gap: 0.75rem; align-items: flex-start;
    border-radius: 12px; padding: 0.85rem 1rem; font-size: 0.9rem; line-height: 1.5;
}
.callout .msr { font-size: 22px; margin-top: 1px; }
.callout-info { background: #E8F0FE; color: #174EA6; }
.callout-warn { background: #FEF7E0; color: #8C4A00; }
.callout-err  { background: #FCE8E6; color: #A50E0E; }

/* ---------- Empty state + prompt chips ---------- */
.empty-title { font-size: 1.05rem; font-weight: 500; color: #202124; margin: 0.5rem 0 0.2rem; }
.empty-sub { font-size: 0.88rem; color: #5F6368; margin-bottom: 0.6rem; }
[class*="st-key-chips_"] button {
    border-radius: 999px !important; border: 1px solid #DADCE0 !important;
    background: #FFFFFF !important; color: #3C4043 !important;
    font-size: 0.84rem !important; font-weight: 400 !important;
}
[class*="st-key-chips_"] button:hover { background: #F1F3F4 !important; border-color: #BDC1C6 !important; color: #1967D2 !important; }

/* ---------- Destructive buttons (key prefix danger_) ---------- */
[class*="st-key-danger_"] button { color: #C5221F !important; border-color: #F6AEA9 !important; background: #FFFFFF !important; }
[class*="st-key-danger_"] button:hover { background: #FCE8E6 !important; border-color: #D93025 !important; }

/* ---------- Inline form errors ---------- */
.field-error { font-size: 0.8rem; color: #C5221F; margin-top: -0.4rem; }

/* ---------- Chat ---------- */
[data-testid="stChatInput"] textarea { font-size: 0.95rem !important; }

/* ---------- Deep agent side panel ---------- */
.panel-label {
    font-size: 0.72rem; font-weight: 500; letter-spacing: 0.06em; text-transform: uppercase;
    color: #5F6368; margin: 0 0 0.6rem 0; display: flex; align-items: center; justify-content: space-between;
}
.panel-label span {
    background: #F1F3F4; color: #5F6368; border-radius: 999px;
    padding: 0.02rem 0.55rem; font-size: 0.7rem; letter-spacing: 0; text-transform: none;
}
.file-meta { color: #80868B; font-size: 0.74rem; }
.todo-row { font-size: 0.85rem; color: #3C4043; padding: 0.2rem 0; line-height: 1.5; }
.todo-row.done { color: #80868B; text-decoration: line-through; }
.dot { display: inline-block; width: 8px; height: 8px; border-radius: 50%; margin-right: 0.55rem; }
.d-done { background: #1E8E3E; } .d-prog { background: #F9AB00; } .d-todo { background: #DADCE0; }
.empty { color: #80868B; font-size: 0.84rem; }

.footer-note { text-align: center; font-size: 0.74rem; color: #9AA0A6; margin-top: 2rem; }
</style>
"""


def apply_theme_css() -> None:
    """Inject the shared stylesheet. Called once per run by the app shell."""
    st.markdown(_THEME_CSS, unsafe_allow_html=True)
