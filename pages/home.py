"""
Home - module launcher.

Keys live in the sidebar (see utils.ui), so this page is only about choosing
where to start. Each card shows whether its module is ready to use.
"""

import streamlit as st

from utils.styles import PALETTE
from utils.ui import KEYS, MODULES, callout, icon_tile, key_is_set, keys_dialog, missing_keys, status_pill

dots = "".join(f'<span style="background:{PALETTE[c]["main"]}"></span>' for c in ("blue", "red", "yellow", "green"))
st.markdown(f'<div class="hero-dots">{dots}</div>', unsafe_allow_html=True)
st.markdown('<div class="hero-title">Build with LLMs, one pattern at a time</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="hero-sub">Five hands-on modules, from a plain chat model to a deep agent '
    "that plans and creates files. Start anywhere; each card shows what it needs.</div>",
    unsafe_allow_html=True,
)

if not key_is_set("openai"):
    with st.container(border=False):
        callout(
            "<b>Start by adding your OpenAI key.</b> Every module uses it. You can add or change "
            "keys any time from <b>API keys</b> in the sidebar.",
            "info", "key",
        )
        if st.button("Add API keys", type="primary", icon=":material/key:", key="home_add_keys"):
            keys_dialog("openai")

ready = sum(not missing_keys(mid) for mid in MODULES)
st.markdown(
    f'<div class="sb-label" style="margin-top:1.5rem">Modules · {ready} of {len(MODULES)} ready</div>',
    unsafe_allow_html=True,
)

for mid, m in MODULES.items():
    missing = missing_keys(mid)
    with st.container(border=True, key=f"card_{mid}"):
        info_col, btn_col = st.columns([4, 1.3], vertical_alignment="center")
        with info_col:
            st.markdown(
                f"""
                <div class="mod">
                    {icon_tile(mid, "mod-icon")}
                    <div>
                        <div class="mod-title">{m['title']}</div>
                        <div class="mod-desc">{m['desc']}</div>
                        <div class="mod-meta">{status_pill(mid)}</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with btn_col:
            if missing:
                if st.button("Add key", key=f"add_{mid}", icon=":material/key:", width="stretch",
                             help=f"Add your {' and '.join(KEYS[k]['label'] for k in missing)} key"):
                    keys_dialog(missing[0])
            elif st.button("Open", key=f"open_{mid}", type="primary",
                           icon=":material/arrow_forward:", width="stretch"):
                st.switch_page(m["page"])

st.markdown('<div class="footer-note">LLM Bootcamp · Session project</div>', unsafe_allow_html=True)
