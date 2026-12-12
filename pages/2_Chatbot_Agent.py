"""
Search agent - AI agent with live web search via Tavily.
"""

# =============================================================================
# IMPORTS
# =============================================================================

import streamlit as st
import os

from utils.formatting import render_assistant_text as _render_assistant_text
from utils.ui import friendly_error, page_header, render_prompt_chips, require_keys, sidebar_section, take_pending_prompt
from langchain_openai import ChatOpenAI
from langchain_tavily import TavilySearch
from langchain.agents import create_agent

MODULE = "search"

# =============================================================================
# HEADER + KEY CHECK
# =============================================================================

page_header(MODULE)
require_keys(MODULE)
openai_key = st.session_state.openai_key
tavily_key = st.session_state.tavily_key


# =============================================================================
# SESSION STATE
# =============================================================================

if "agent" not in st.session_state:
    st.session_state.agent = None

if "agent_messages" not in st.session_state:
    st.session_state.agent_messages = []


# =============================================================================
# SIDEBAR
# =============================================================================

with sidebar_section("This chat"):
    if st.button("New chat", icon=":material/add_comment:", width="stretch"):
        st.session_state.agent_messages = []
        st.session_state.agent = None
        st.rerun()


# =============================================================================
# CREATE AGENT
# =============================================================================

if not st.session_state.agent:
    os.environ["OPENAI_API_KEY"] = openai_key
    os.environ["TAVILY_API_KEY"] = tavily_key

    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    search_tool = TavilySearch(
        max_results=5,
        description=(
            "Search the live web for up-to-date information, "
            "latest figures, prices, releases, sports scores, or anything that may have "
            "changed after the model's knowledge cutoff. Input should always be a search query string."
        ),
    )

    st.session_state.agent = create_agent(llm, tools=[search_tool])


# =============================================================================
# CHAT HISTORY / EMPTY STATE
# =============================================================================

pending = take_pending_prompt(MODULE)

if not st.session_state.agent_messages and not pending:
    render_prompt_chips(MODULE, MODULE, "Ask about anything happening now",
                        "This agent searches the web, so it can answer questions about recent events.")

for message in st.session_state.agent_messages:
    with st.chat_message(message["role"]):
        if message["role"] == "assistant":
            _render_assistant_text(message["content"])
        else:
            st.write(message["content"])


# =============================================================================
# USER INPUT
# =============================================================================

user_input = st.chat_input("Ask anything, including today's news") or pending

if user_input:
    st.session_state.agent_messages.append({"role": "user", "content": user_input})

    with st.chat_message("user"):
        st.write(user_input)

    with st.chat_message("assistant"):
        with st.spinner("Searching the web and reading results…"):
            try:
                response = st.session_state.agent.invoke({
                    "messages": st.session_state.agent_messages
                })
            except Exception as e:
                st.session_state.agent_messages.pop()  # let the user resend after fixing the problem
                friendly_error("The search agent couldn't finish. Check your OpenAI and Tavily keys, then try again.", e)
                st.stop()
            response_text = response["messages"][-1].content
            _render_assistant_text(response_text)
            st.session_state.agent_messages.append({
                "role": "assistant",
                "content": response_text
            })
