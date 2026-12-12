"""
Document Q&A - RAG over PDF documents.
"""

# =============================================================================
# IMPORTS
# =============================================================================

import streamlit as st
import os

from utils.formatting import render_assistant_text
from utils.ui import friendly_error, page_header, pill, render_prompt_chips, require_keys, sidebar_section, take_pending_prompt
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_core.prompts import ChatPromptTemplate
from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter

MODULE = "rag"
SAMPLE_PDF = os.path.join("datasets", "sample_company_handbook.pdf")
SAMPLE_NAME = os.path.basename(SAMPLE_PDF)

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
    "vector_store": None,
    "rag_llm": None,
    "rag_messages": [],
    "processed_files": [],
    "rag_docs": [],          # [{"name": ..., "pages": ...}] for the loaded-documents list
    "rag_uploader_v": 0,     # bump to reset the file uploader
}.items():
    if _k not in st.session_state:
        st.session_state[_k] = _v


def reset_documents():
    st.session_state.vector_store = None
    st.session_state.rag_llm = None
    st.session_state.rag_messages = []
    st.session_state.processed_files = []
    st.session_state.rag_docs = []
    st.session_state.rag_uploader_v += 1


# =============================================================================
# SIDEBAR
# =============================================================================

with sidebar_section("This chat"):
    if st.button("New chat", icon=":material/add_comment:", width="stretch"):
        st.session_state.rag_messages = []
        st.rerun()
    if st.session_state.vector_store is not None:
        if st.button("Remove documents", icon=":material/delete:", width="stretch", key="danger_rag_clear"):
            reset_documents()
            st.rerun()


# =============================================================================
# PDF PROCESSING
# =============================================================================

def process_documents(files):
    """files: list of (name, bytes). Builds the vector store and resets the chat.

    Returns True on success; on failure shows a friendly error and returns False.
    """
    error = None
    with st.spinner(f"Reading and indexing {len(files)} document(s)…"):
        documents, info = [], []
        os.makedirs("tmp", exist_ok=True)
        for name, data in files:
            file_path = os.path.join("tmp", os.path.basename(name))
            with open(file_path, "wb") as f:
                f.write(data)
            pages = PyPDFLoader(file_path).load()
            documents.extend(pages)
            info.append({"name": name, "pages": len(pages)})

        text_splitter = RecursiveCharacterTextSplitter(chunk_size=1500, chunk_overlap=200)
        chunks = text_splitter.split_documents(documents)

        try:
            embeddings = OpenAIEmbeddings(api_key=openai_key)
            vector_store = FAISS.from_documents(chunks, embeddings)
        except Exception as e:
            error = e

    if error is not None:
        friendly_error("Couldn't index the documents. Check that your OpenAI key is valid, then try again.", error)
        return False

    st.session_state.vector_store = vector_store
    st.session_state.rag_llm = ChatOpenAI(model="gpt-4o-mini", temperature=0, api_key=openai_key)
    st.session_state.rag_messages = []
    st.session_state.processed_files = [n for n, _ in files]
    st.session_state.rag_docs = info
    st.session_state["_rag_indexed"] = len(files)
    return True


def uploader():
    return st.file_uploader(
        "Upload PDF documents",
        type=["pdf"],
        accept_multiple_files=True,
        key=f"rag_uploader_{st.session_state.rag_uploader_v}",
    )


# =============================================================================
# DOCUMENTS: empty state or loaded list
# =============================================================================

if st.session_state.get("_rag_indexed"):
    n = st.session_state.pop("_rag_indexed")
    st.toast(f"Indexed {n} document{'s' if n != 1 else ''}", icon=":material/check_circle:")

if st.session_state.vector_store is None:
    with st.container(border=True):
        st.markdown("#### Add documents to ask about")
        st.caption("Upload one or more PDFs, or try it right away with a sample employee handbook.")
        uploaded_files = uploader()
        if os.path.isfile(SAMPLE_PDF) and st.button(
                "Use the sample handbook", icon=":material/description:", key="rag_sample"):
            with open(SAMPLE_PDF, "rb") as fh:
                if process_documents([(SAMPLE_NAME, fh.read())]):
                    st.rerun()
else:
    docs_html = " ".join(
        pill(f"{d['name']} · {d['pages']} page{'s' if d['pages'] != 1 else ''}", "info", "description")
        for d in st.session_state.rag_docs
    )
    st.markdown(f'<div class="sb-label">Loaded documents</div>{docs_html}', unsafe_allow_html=True)
    with st.expander("Add or replace documents", icon=":material/upload_file:"):
        uploaded_files = uploader()

if uploaded_files:
    current = [f.name for f in uploaded_files]
    if st.session_state.processed_files != current:
        if process_documents([(f.name, f.getvalue()) for f in uploaded_files]):
            st.rerun()


# =============================================================================
# CHAT INTERFACE
# =============================================================================

if st.session_state.vector_store is not None:
    st.markdown("")
    pending = take_pending_prompt(MODULE)
    using_sample = st.session_state.processed_files == [SAMPLE_NAME]

    if not st.session_state.rag_messages and not pending:
        if using_sample:
            render_prompt_chips(MODULE, MODULE, "Ask about the handbook",
                                "Answers come only from the document, so you can check them against it.")
        else:
            st.markdown('<div class="empty-title">Ask about your documents</div>'
                        '<div class="empty-sub">Answers come only from what you uploaded.</div>',
                        unsafe_allow_html=True)

    for message in st.session_state.rag_messages:
        with st.chat_message(message["role"]):
            if message["role"] == "assistant":
                render_assistant_text(message["content"])
            else:
                st.write(message["content"])

    user_input = st.chat_input("Ask a question about your documents") or pending

    if user_input:
        st.session_state.rag_messages.append({"role": "user", "content": user_input})

        with st.chat_message("user"):
            st.write(user_input)

        with st.chat_message("assistant"):
            with st.spinner("Searching your documents…"):
                try:
                    retriever = st.session_state.vector_store.as_retriever()
                    docs = retriever.invoke(user_input)
                    context = "\n\n---\n\n".join(doc.page_content for doc in docs[:5])

                    if not context.strip():
                        response_text = "I couldn't find relevant information in the uploaded documents."
                    else:
                        prompt = ChatPromptTemplate.from_messages([
                            ("system", "Answer the question using ONLY the provided context. Be concise and accurate."),
                            ("human", "Question: {question}\n\nContext: {context}\n\nAnswer:")
                        ])
                        response = st.session_state.rag_llm.invoke(
                            prompt.format_messages(question=user_input, context=context)
                        )
                        response_text = response.content
                except Exception as e:
                    st.session_state.rag_messages.pop()
                    friendly_error("Couldn't answer that. Check that your OpenAI key is valid, then try again.", e)
                    st.stop()

                render_assistant_text(response_text)
                st.session_state.rag_messages.append({
                    "role": "assistant",
                    "content": response_text
                })
