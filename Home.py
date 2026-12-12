"""
LLM Bootcamp Project - Home Page

Guided two-step flow:
  1. Connect your API keys  (collapses to a status row once OpenAI is set)
  2. Choose a module        (each card shows which keys it needs and whether it's ready)
"""

import streamlit as st
from utils.styles import apply_home_css

# ============================================================================
# PAGE CONFIGURATION
# ============================================================================

st.set_page_config(
    page_title="LLM Bootcamp Project",
    page_icon=None,
    layout="centered",
    initial_sidebar_state="expanded",
)

apply_home_css()

# ============================================================================
# SESSION STATE
# ============================================================================

for _key in ("openai_key", "tavily_key"):
    if _key not in st.session_state:
        st.session_state[_key] = ""

# ============================================================================
# DATA
# ============================================================================

KEYS = {
    "openai": {
        "label": "OpenAI",
        "state": "openai_key",
        "prefix": "sk-",
        "placeholder": "sk-proj-...",
        "help_url": "https://academy.datasciencedojo.com/pages/how-to-create-your-own-openai-api-key",
        "purpose": "Required for every module.",
    },
    "tavily": {
        "label": "Tavily",
        "state": "tavily_key",
        "prefix": "tvly-",
        "placeholder": "tvly-...",
        "help_url": "https://academy.datasciencedojo.com/courses/take/final-project-build-a-multi-agent-llm-application/texts/69077479-tavily-search-api-key-setup-guide",
        "purpose": "Only needed for Chatbot Agent (web search).",
    },
}

# Titles match the sidebar navigation so the two never disagree.
MODULES = [
    {
        "num": "01",
        "title": "Basic Chatbot",
        "desc": "Chat directly with a language model. No tools, no retrieval, just the base model.",
        "needs": ["openai"],
        "page": "pages/1_Basic_Chatbot.py",
    },
    {
        "num": "02",
        "title": "Chatbot Agent",
        "desc": "Adds live web search via Tavily so answers can draw on current information.",
        "needs": ["openai", "tavily"],
        "page": "pages/2_Chatbot_Agent.py",
    },
    {
        "num": "03",
        "title": "RAG",
        "desc": "Upload documents and ask questions about them. Answers are grounded in your own sources.",
        "needs": ["openai"],
        "page": "pages/3_RAG.py",
    },
    {
        "num": "04",
        "title": "MCP Agent",
        "desc": "Tool use through the Model Context Protocol, connecting the model to external services.",
        "needs": ["openai"],
        "page": "pages/4_MCP_Agent.py",
    },
    {
        "num": "05",
        "title": "Deep Agent Skill Architecture",
        "desc": "A deep agent with planning, a workspace filesystem, and Skills for Excel, Word, PDF and data analysis.",
        "needs": ["openai"],
        "page": "pages/5_Deep_Agent_Skill_Architecture.py",
    },
]


def is_set(key_id: str) -> bool:
    return bool(st.session_state[KEYS[key_id]["state"]])


def chip(key_id: str) -> str:
    """Status chip for one key: filled when set, outlined when missing."""
    ok = is_set(key_id)
    cls = "chip chip-ok" if ok else "chip chip-missing"
    mark = "&#10003;" if ok else "&#9675;"
    return f'<span class="{cls}">{mark} {KEYS[key_id]["label"]}</span>'


def step_header(num: int, title: str, right_html: str = "") -> None:
    st.markdown(
        f"""
        <div class="step-head">
            <div class="step-left"><span class="step-num">{num}</span>
            <span class="step-title">{title}</span></div>
            <div class="step-right">{right_html}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================================
# HERO
# ============================================================================

st.markdown('<div class="page-title">LLM Bootcamp</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="page-sub">Five hands-on modules, from a plain chat model to a '
    "deep agent with skills. Connect your keys, then pick where to start.</div>",
    unsafe_allow_html=True,
)

# Confirmation from the previous run's save (st.rerun drops in-run messages)
if st.session_state.pop("_keys_saved", False):
    st.toast("API keys saved")

# ============================================================================
# STEP 1 — CONNECT YOUR KEYS
# ============================================================================


def render_key_form() -> None:
    with st.form("api_keys", border=False):
        cols = st.columns(2)
        inputs, slots = {}, {}
        for col, key_id in zip(cols, KEYS):
            meta = KEYS[key_id]
            with col:
                saved = is_set(key_id)
                inputs[key_id] = st.text_input(
                    f"{meta['label']} API key",
                    type="password",
                    placeholder="Saved. Leave blank to keep" if saved else meta["placeholder"],
                    help=f"{meta['purpose']} [How to get one]({meta['help_url']})",
                )
                slots[key_id] = st.empty()  # inline validation message

        submitted = st.form_submit_button("Save keys", type="primary", width="stretch")

    if not submitted:
        return

    errors = {}
    for key_id, value in inputs.items():
        value = value.strip()
        if value and not value.startswith(KEYS[key_id]["prefix"]):
            errors[key_id] = f"{KEYS[key_id]['label']} keys start with “{KEYS[key_id]['prefix']}”."
        inputs[key_id] = value

    if errors:
        for key_id, msg in errors.items():
            slots[key_id].markdown(f'<div class="field-error">{msg}</div>', unsafe_allow_html=True)
        return

    if not any(inputs.values()):
        slots["openai"].markdown('<div class="field-error">Enter at least one key.</div>', unsafe_allow_html=True)
        return

    # Blank fields keep their current value, so editing one key never wipes the other.
    for key_id, value in inputs.items():
        if value:
            st.session_state[KEYS[key_id]["state"]] = value
    st.session_state["_keys_saved"] = True
    st.rerun()


status_row = " ".join(chip(k) for k in KEYS)
step_header(1, "Connect your keys", status_row)

if not is_set("openai"):
    st.markdown(
        '<div class="step-hint">An OpenAI key unlocks every module. '
        "Add a Tavily key too if you want web search.</div>",
        unsafe_allow_html=True,
    )
    render_key_form()
else:
    with st.expander("Edit keys"):
        render_key_form()

# ============================================================================
# STEP 2 — CHOOSE A MODULE
# ============================================================================

ready_count = sum(all(is_set(k) for k in m["needs"]) for m in MODULES)
step_header(2, "Choose a module", f'<span class="ready-count">{ready_count} of {len(MODULES)} ready</span>')

for m in MODULES:
    missing = [k for k in m["needs"] if not is_set(k)]
    needs_html = " ".join(chip(k) for k in m["needs"])

    with st.container(border=True):
        text_col, btn_col = st.columns([4, 1.25], vertical_alignment="center")
        with text_col:
            st.markdown(
                f"""
                <div class="module-head">
                    <span class="module-number">{m['num']}</span>
                    <span class="module-title">{m['title']}</span>
                </div>
                <div class="module-desc">{m['desc']}</div>
                <div class="module-needs"><span class="needs-label">Needs</span>{needs_html}</div>
                """,
                unsafe_allow_html=True,
            )
        with btn_col:
            if missing:
                label = f"Add {KEYS[missing[0]]['label']} key"
                st.button(label, key=m["page"], disabled=True, width="stretch")
            elif st.button("Open →", key=m["page"], type="primary", width="stretch"):
                st.switch_page(m["page"])

# ============================================================================
# FOOTER
# ============================================================================

st.markdown('<div class="footer-note">LLM Bootcamp · Session Project</div>', unsafe_allow_html=True)
