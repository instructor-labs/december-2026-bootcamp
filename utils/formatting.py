"""
Shared assistant-response rendering for the LLM Bootcamp Project.

Why this exists (Day 5 retro fix — "answer/response formatting issues seen
during the final project"):

Model responses sometimes contain Markdown links, e.g. `[label](https://...)`,
especially from the search agent (Tavily) and MCP tools. `st.write()` renders
plain strings through Streamlit's Markdown pipeline, but it also HTML-escapes
raw angle brackets and can leave link syntax looking broken or, worse, let
literal HTML from a tool result leak into the page unescaped. This mirrored
what participants hit during the final project: URLs and bold/italic markup
in agent answers either printed literally (`[Docs](https://example.com)`
instead of a clickable link) or broke the layout.

`render_assistant_text()` fixes this once, consistently: it escapes all text
by default (safe against stray HTML from tool output) and converts ONLY
well-formed Markdown links into real `<a>` tags. Every page that displays a
model-generated answer should call this instead of `st.write(...)` for the
assistant role.
"""

import html
import re

import streamlit as st

_MD_LINK = re.compile(r"\[([^\]]*)\]\(([^)]*)\)")


def render_assistant_text(text: str) -> None:
    """Render model/agent output safely, turning Markdown links into real
    clickable links and escaping everything else. Use this for ASSISTANT
    messages; plain user input can still use st.write()."""
    text = text or ""
    parts: list[str] = []
    last = 0
    for m in _MD_LINK.finditer(text):
        parts.append(html.escape(text[last: m.start()]))
        label, raw_url = m.group(1), m.group(2).strip()
        if raw_url.startswith(("http://", "https://")):
            href = html.escape(raw_url, quote=True)
            parts.append(
                f'<a href="{href}" target="_blank" rel="noopener noreferrer">'
                f"{html.escape(label)}</a>"
            )
        else:
            parts.append(html.escape(m.group(0)))
        last = m.end()
    parts.append(html.escape(text[last:]))
    st.markdown(
        f'<div style="white-space: pre-wrap;">{"".join(parts)}</div>',
        unsafe_allow_html=True,
    )
