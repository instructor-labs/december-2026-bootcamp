"""
Basic Chatbot with LangGraph
"""

# =============================================================================
# IMPORTS
# =============================================================================

import streamlit as st
from langchain_openai import ChatOpenAI
from utils.formatting import render_assistant_text
from utils.ui import friendly_error, page_header, render_prompt_chips, require_keys, sidebar_section, take_pending_prompt
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from typing import Annotated
from typing_extensions import TypedDict

MODULE = "basic"

# =============================================================================
# HEADER + KEY CHECK
# =============================================================================

page_header(MODULE)
require_keys(MODULE)
openai_key = st.session_state.openai_key


# =============================================================================
# SESSION STATE
# =============================================================================

if "llm" not in st.session_state:
    st.session_state.llm = None

if "messages" not in st.session_state:
    st.session_state.messages = []

if "chatbot" not in st.session_state:
    st.session_state.chatbot = None


# =============================================================================
# SIDEBAR
# =============================================================================

with sidebar_section("This chat"):
    if st.button("New chat", icon=":material/add_comment:", width="stretch"):
        st.session_state.messages = []
        st.session_state.chatbot = None
        st.session_state.llm = None
        st.rerun()


# =============================================================================
# INITIALIZE AI
# =============================================================================

if not st.session_state.llm:
    st.session_state.llm = ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0.7,
        api_key=openai_key
    )


# =============================================================================
# BUILD CHATBOT GRAPH
# =============================================================================

if st.session_state.llm and not st.session_state.chatbot:

    class State(TypedDict):
        messages: Annotated[list, add_messages]

    def chatbot_node(state: State):
        system_msg = SystemMessage(
            content="You are a helpful and friendly AI assistant. Have natural conversations with users."
        )
        messages = [system_msg] + state["messages"]
        response = st.session_state.llm.invoke(messages)
        return {"messages": [response]}

    workflow = StateGraph(State)
    workflow.add_node("chatbot", chatbot_node)
    workflow.add_edge(START, "chatbot")
    workflow.add_edge("chatbot", END)
    st.session_state.chatbot = workflow.compile()


# =============================================================================
# CHAT HISTORY / EMPTY STATE
# =============================================================================

pending = take_pending_prompt(MODULE)

if not st.session_state.messages and not pending:
    render_prompt_chips(MODULE, MODULE, "What would you like to talk about?",
                        "Pick a suggestion or type your own message below.")

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        if message["role"] == "assistant":
            render_assistant_text(message["content"])
        else:
            st.write(message["content"])


# =============================================================================
# USER INPUT
# =============================================================================

user_input = st.chat_input("Message the chatbot") or pending

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.write(user_input)

    with st.chat_message("assistant"):
        with st.spinner("Thinking…"):
            messages = []
            for msg in st.session_state.messages:
                if msg["role"] == "user":
                    messages.append(HumanMessage(content=msg["content"]))
                else:
                    messages.append(AIMessage(content=msg["content"]))

            try:
                result = st.session_state.chatbot.invoke({"messages": messages})
            except Exception as e:
                st.session_state.messages.pop()  # let the user resend after fixing the problem
                friendly_error("The model didn't respond. Check that your OpenAI key is valid, then try again.", e)
                st.stop()
            response = result["messages"][-1].content

            render_assistant_text(response)
            st.session_state.messages.append({"role": "assistant", "content": response})
