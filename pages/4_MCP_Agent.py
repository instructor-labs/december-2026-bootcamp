"""
MCP Agent - AI agent with Model Context Protocol server integration.
"""

# =============================================================================
# IMPORTS
# =============================================================================

import streamlit as st
import asyncio
import os
from urllib.parse import urlparse

import nest_asyncio

from utils.formatting import render_assistant_text
from utils.ui import friendly_error, page_header, pill, render_prompt_chips, require_keys, sidebar_section, take_pending_prompt

nest_asyncio.apply()

from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI

MODULE = "mcp"
GUIDE_URL = ("https://academy.datasciencedojo.com/courses/take/final-project-build-a-multi-agent-llm-application/"
             "texts/74490959-zapier-mcp-setup-guide")

# =============================================================================
# HEADER + KEY CHECK
# =============================================================================

page_header(MODULE)
require_keys(MODULE)
openai_key = st.session_state.openai_key


# =============================================================================
# SESSION STATE
# =============================================================================

for _k, _v in {
    "mcp_server_url": "",
    "mcp_api_key": "",
    "mcp_agent": None,
    "mcp_messages": [],
    "mcp_last_url": "",     # what the user typed, kept if connecting fails
    "mcp_error": None,      # (message, detail) from the last failed connection
}.items():
    if _k not in st.session_state:
        st.session_state[_k] = _v


def disconnect():
    st.session_state.mcp_server_url = ""
    st.session_state.mcp_api_key = ""
    st.session_state.mcp_agent = None
    st.session_state.mcp_messages = []


# =============================================================================
# CONNECT CARD (shown until a server is connected)
# =============================================================================

if not st.session_state.mcp_server_url:
    if st.session_state.mcp_error:
        msg, detail = st.session_state.mcp_error
        friendly_error(msg)
        with st.expander("Technical details"):
            st.code(detail, language="text")

    with st.container(border=True):
        st.markdown("#### Connect an MCP server")
        st.markdown(
            "Paste the URL of a server that speaks the Model Context Protocol. Add a token if the "
            f"server needs an Authorization header, as Zapier MCP does. [Set up Zapier MCP]({GUIDE_URL})"
        )
        with st.form("mcp_connect", border=False):
            # A stable key (not value=) so the field keeps what the user types across reruns;
            # the last attempted URL is restored through session state after a failed connection.
            if "mcp_url_input" not in st.session_state:
                st.session_state.mcp_url_input = st.session_state.mcp_last_url
            server_url = st.text_input("Server URL", key="mcp_url_input",
                                       placeholder="https://mcp.zapier.com/api/mcp/s/…")
            mcp_api_key = st.text_input("Token (optional)", type="password")
            url_error = st.empty()
            connect = st.form_submit_button("Connect", type="primary", icon=":material/link:")

        if connect:
            server_url = server_url.strip()
            st.session_state.mcp_last_url = server_url
            if server_url.startswith(("http://", "https://")):
                st.session_state.mcp_server_url = server_url
                st.session_state.mcp_api_key = mcp_api_key
                st.session_state.mcp_error = None
                st.rerun()
            else:
                url_error.markdown('<div class="field-error">Enter a URL that starts with http:// or https://.</div>',
                                   unsafe_allow_html=True)
    st.stop()


# =============================================================================
# SIDEBAR
# =============================================================================

with sidebar_section("This chat"):
    if st.button("New chat", icon=":material/add_comment:", width="stretch"):
        st.session_state.mcp_messages = []
        st.rerun()
    if st.button("Disconnect server", icon=":material/link_off:", width="stretch", key="danger_mcp_disconnect"):
        disconnect()
        st.rerun()


# =============================================================================
# INITIALIZE MCP AGENT
# =============================================================================

def _fail(message: str, exc: BaseException):
    if hasattr(exc, "exceptions"):  # ExceptionGroup (avoids needing Python 3.11+)
        detail = "\n".join(f"{type(e).__name__}: {e}" for e in exc.exceptions)
    else:
        detail = f"{type(exc).__name__}: {exc}"
    st.session_state.mcp_error = (message, detail)
    disconnect()
    st.rerun()


if not st.session_state.mcp_agent:
    with st.spinner("Connecting to the MCP server and loading its tools…"):
        os.environ["OPENAI_API_KEY"] = openai_key

        async def init_agent():
            server_cfg = {
                "url": st.session_state.mcp_server_url,
                "transport": "streamable_http",
            }
            if st.session_state.mcp_api_key:
                server_cfg["headers"] = {
                    "Authorization": f"Bearer {st.session_state.mcp_api_key}"
                }
            client = MultiServerMCPClient({"server": server_cfg})
            tools = await client.get_tools()
            llm = ChatOpenAI(model="gpt-4o", temperature=0)
            return create_agent(llm, tools=tools), [t.name for t in tools]

        try:
            agent, tool_names = asyncio.get_event_loop().run_until_complete(init_agent())
            st.session_state.mcp_agent = agent
            st.session_state.mcp_tools = tool_names
        except BaseException as e:  # ExceptionGroup from the MCP client, or a plain error
            if isinstance(e, (KeyboardInterrupt, SystemExit)):
                raise
            _fail("Couldn't connect to the MCP server. Check the URL and token, then try again.", e)


# =============================================================================
# CONNECTION STATUS
# =============================================================================

host = urlparse(st.session_state.mcp_server_url).netloc or st.session_state.mcp_server_url
tools = st.session_state.get("mcp_tools", [])
st.markdown(
    pill(f"Connected to {host}", "ok", "link") + " "
    + pill(f"{len(tools)} tool{'s' if len(tools) != 1 else ''} available", "info", "build"),
    unsafe_allow_html=True,
)
if tools:
    with st.expander("See available tools", icon=":material/build:"):
        st.markdown("\n".join(f"- `{t}`" for t in tools))


# =============================================================================
# CHAT HISTORY / EMPTY STATE
# =============================================================================

pending = take_pending_prompt(MODULE)

if not st.session_state.mcp_messages and not pending:
    render_prompt_chips(MODULE, MODULE, "Put the server's tools to work",
                        "Ask what it can do, or describe a task for its tools.")

for message in st.session_state.mcp_messages:
    with st.chat_message(message["role"]):
        if message["role"] == "assistant":
            render_assistant_text(message["content"])
        else:
            st.write(message["content"])


# =============================================================================
# USER INPUT
# =============================================================================

user_input = st.chat_input("Ask the agent to use its tools") or pending

if user_input:
    st.session_state.mcp_messages.append({"role": "user", "content": user_input})

    with st.chat_message("user"):
        st.write(user_input)

    with st.chat_message("assistant"):
        with st.spinner("Working with the MCP tools…"):
            async def run_agent():
                return await st.session_state.mcp_agent.ainvoke({
                    "messages": st.session_state.mcp_messages
                })

            try:
                response = asyncio.get_event_loop().run_until_complete(run_agent())
                response_text = response["messages"][-1].content
                render_assistant_text(response_text)
                st.session_state.mcp_messages.append({
                    "role": "assistant",
                    "content": response_text
                })
            except Exception as e:
                st.session_state.mcp_messages.pop()
                friendly_error("The agent couldn't finish that request. Try again, or reconnect the server.", e)
