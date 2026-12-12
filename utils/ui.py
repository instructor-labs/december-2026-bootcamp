"""
Shared UI building blocks for the LLM Bootcamp app.

- MODULES: the single source of truth for every module's name, icon, color,
  required keys, page file and suggested prompts. The navigation, the Home
  launcher and every page header read from it, so names can't drift apart.
- API keys: a sidebar status panel and a dialog to add or edit keys, so a
  missing key can be fixed from any page.
- Page pieces: page_header(), require_keys(), prompt chips and sidebar
  sections, so every module page looks and behaves the same.
"""

import html

import streamlit as st

from utils.styles import PALETTE

# ============================================================================
# REGISTRY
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
        "purpose": "Only the Search agent needs it.",
    },
}

MODULES = {
    "basic": {
        "num": "01",
        "title": "Basic chatbot",
        "desc": "Talk to a language model directly, with no tools or retrieval.",
        "icon": "chat",
        "color": "blue",
        "needs": ["openai"],
        "page": "pages/1_Basic_Chatbot.py",
        "url": "basic-chatbot",
        "prompts": [
            "Explain LLM temperature to a beginner",
            "Write a haiku about debugging",
            "Give me three good uses for a chatbot",
        ],
    },
    "search": {
        "num": "02",
        "title": "Search agent",
        "desc": "An agent that answers with live web search through Tavily.",
        "icon": "travel_explore",
        "color": "green",
        "needs": ["openai", "tavily"],
        "page": "pages/2_Chatbot_Agent.py",
        "url": "search-agent",
        "prompts": [
            "What's the biggest AI news this week?",
            "What's the weather in Tokyo today?",
            "Who won the most recent Formula 1 race?",
        ],
    },
    "rag": {
        "num": "03",
        "title": "Document Q&A",
        "desc": "Upload PDFs and get answers grounded in them (RAG).",
        "icon": "find_in_page",
        "color": "yellow",
        "needs": ["openai"],
        "page": "pages/3_RAG.py",
        "url": "document-qa",
        "prompts": [
            "How many PTO days do employees get?",
            "What's the remote work policy?",
            "Which expenses need director approval?",
        ],
    },
    "mcp": {
        "num": "04",
        "title": "MCP agent",
        "desc": "Connect the model to external tools through the Model Context Protocol.",
        "icon": "hub",
        "color": "red",
        "needs": ["openai"],
        "page": "pages/4_MCP_Agent.py",
        "url": "mcp-agent",
        "prompts": [
            "What tools can you use?",
            "Show me what one of your tools can do",
        ],
    },
    "deep": {
        "num": "05",
        "title": "Deep agent",
        "desc": "Plans its work, creates files, and loads Skills for Excel, Word, PDF and data analysis.",
        "icon": "account_tree",
        "color": "purple",
        "needs": ["openai"],
        "page": "pages/5_Deep_Agent_Skill_Architecture.py",
        "url": "deep-agent",
        "prompts": [
            "Analyze sample_sales_data.csv and summarize revenue by region",
            "Create an Excel budget for a 3-day team offsite",
            "Write a one-page Word memo about our Q3 goals",
        ],
    },
}

HOME_PAGE = "pages/home.py"


def init_state() -> None:
    for meta in KEYS.values():
        st.session_state.setdefault(meta["state"], "")


def key_is_set(key_id: str) -> bool:
    return bool(st.session_state.get(KEYS[key_id]["state"]))


def missing_keys(module_id: str) -> list:
    return [k for k in MODULES[module_id]["needs"] if not key_is_set(k)]


def _msr(name: str) -> str:
    return f'<span class="msr" aria-hidden="true">{name}</span>'


def pill(text: str, kind: str = "ok", icon: str = "") -> str:
    """Status pill HTML. kind: ok (green), warn (yellow), err (red), info (blue)."""
    return f'<span class="pill pill-{kind}">{_msr(icon) if icon else ""}{html.escape(text)}</span>'


def status_pill(module_id: str) -> str:
    missing = missing_keys(module_id)
    if not missing:
        return pill("Ready", "ok", "check_circle")
    return pill(f"Needs {' + '.join(KEYS[k]['label'] for k in missing)} key", "warn", "key")


def icon_tile(module_id: str, cls: str = "ph-icon") -> str:
    m = MODULES[module_id]
    c = PALETTE[m["color"]]
    return f'<div class="{cls}" style="background:{c["tint"]};color:{c["dark"]}">{_msr(m["icon"])}</div>'


def callout(text_html: str, kind: str = "info", icon: str = "info") -> None:
    st.markdown(f'<div class="callout callout-{kind}">{_msr(icon)}<div>{text_html}</div></div>',
                unsafe_allow_html=True)


# ============================================================================
# API KEYS: dialog + sidebar panel
# ============================================================================

@st.dialog("API keys")
def keys_dialog(focus: str = "") -> None:
    st.caption("Keys are kept for this browser session only and aren't saved to disk. "
               "Leave a field blank to keep the key you already saved.")
    with st.form("keys_form", border=False):
        inputs, slots = {}, {}
        for key_id, meta in KEYS.items():
            saved = key_is_set(key_id)
            inputs[key_id] = st.text_input(
                f"{meta['label']} API key",
                type="password",
                placeholder="Saved. Leave blank to keep" if saved else meta["placeholder"],
                help=f"{meta['purpose']} [How to get one]({meta['help_url']})",
                key=f"dlg_{key_id}",
            )
            slots[key_id] = st.empty()
        submitted = st.form_submit_button("Save keys", type="primary", width="stretch")

    if not submitted:
        return

    values = {k: v.strip() for k, v in inputs.items()}
    errors = {
        k: f"{KEYS[k]['label']} keys start with “{KEYS[k]['prefix']}”."
        for k, v in values.items() if v and not v.startswith(KEYS[k]["prefix"])
    }
    if not errors and not any(values.values()):
        errors[focus or "openai"] = "Enter a key to save."
    if errors:
        for k, msg in errors.items():
            slots[k].markdown(f'<div class="field-error">{msg}</div>', unsafe_allow_html=True)
        return

    for k, v in values.items():
        if v:
            st.session_state[KEYS[k]["state"]] = v
    st.session_state["_keys_saved"] = True
    st.rerun()


def render_sidebar_keys() -> None:
    """Compact key status panel shown in the sidebar on every page."""
    with st.sidebar:
        st.markdown('<div class="sb-label">API keys</div>', unsafe_allow_html=True)
        for key_id, meta in KEYS.items():
            ok = key_is_set(key_id)
            dot = PALETTE["green"]["main"] if ok else PALETTE["yellow"]["main"]
            state = "Connected" if ok else "Not set"
            # A horizontal container, not columns: columns stack on phone-width screens.
            with st.container(horizontal=True, vertical_alignment="center", gap="small"):
                st.markdown(
                    f'<div class="key-row"><span class="key-dot" style="background:{dot}"></span>'
                    f'{meta["label"]} <span class="key-state">· {state}</span></div>',
                    unsafe_allow_html=True, width="stretch",
                )
                if st.button("Edit" if ok else "Add", key=f"sbkey_{key_id}", type="tertiary", width="content"):
                    keys_dialog(key_id)

    if st.session_state.pop("_keys_saved", False):
        st.toast("API keys saved", icon=":material/check_circle:")


# ============================================================================
# PAGE PIECES
# ============================================================================

def page_header(module_id: str) -> None:
    m = MODULES[module_id]
    st.markdown(
        f"""
        <div class="ph">
            {icon_tile(module_id)}
            <div class="ph-text">
                <div class="ph-title">{html.escape(m['title'])}</div>
                <div class="ph-sub">{html.escape(m['desc'])}</div>
            </div>
            {status_pill(module_id)}
        </div>
        """,
        unsafe_allow_html=True,
    )


def require_keys(module_id: str) -> None:
    """Stop the page with a friendly prompt if a required key is missing."""
    missing = missing_keys(module_id)
    if not missing:
        return
    names = " and ".join(KEYS[k]["label"] for k in missing)
    noun = "keys" if len(missing) > 1 else "key"
    with st.container(border=True):
        st.markdown(f"#### Add your {names} {noun} to start")
        st.markdown(
            f"{MODULES[module_id]['title']} needs {'these keys' if len(missing) > 1 else 'this key'} "
            "to call the model. You only add it once; every module can use it after that."
        )
        if st.button(f"Add {names} {noun}", type="primary", icon=":material/key:", key="gate_add_key"):
            keys_dialog(missing[0])
    st.stop()


def sidebar_section(title: str):
    """Labeled block in the sidebar for page-specific actions."""
    box = st.sidebar.container()
    box.markdown(f'<div class="sb-label">{html.escape(title)}</div>', unsafe_allow_html=True)
    return box


def _queue_prompt(state_key: str, prompt: str) -> None:
    st.session_state[f"_pending_{state_key}"] = prompt


def take_pending_prompt(state_key: str):
    """Return a prompt chosen from the chips on the previous click, if any."""
    return st.session_state.pop(f"_pending_{state_key}", None)


def render_prompt_chips(module_id: str, state_key: str, title: str, sub: str = "") -> None:
    """Empty-state heading plus clickable suggested prompts."""
    st.markdown(f'<div class="empty-title">{html.escape(title)}</div>', unsafe_allow_html=True)
    if sub:
        st.markdown(f'<div class="empty-sub">{html.escape(sub)}</div>', unsafe_allow_html=True)
    with st.container(horizontal=True, gap="small", key=f"chips_{state_key}"):
        for i, p in enumerate(MODULES[module_id]["prompts"]):
            st.button(p, key=f"chip_{state_key}_{i}", on_click=_queue_prompt, args=(state_key, p))


def friendly_error(message: str, exc: Exception = None) -> None:
    """Readable error with the technical detail tucked away."""
    callout(html.escape(message), "err", "error")
    if exc is not None:
        with st.expander("Technical details"):
            st.code(f"{type(exc).__name__}: {exc}", language="text")
