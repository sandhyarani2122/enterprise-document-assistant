import html
import uuid
from pathlib import Path

import streamlit as st
from enterprise_document_assistant.complete_rag import (
    ask_question_with_sources,
    build_uploaded_vector_store,
    PROJECT_ROOT,
)


st.set_page_config(
    page_title="Enterprise Document Assistant",
    page_icon="📚",
    layout="centered"
)

st.title("📚 Enterprise Document Assistant")

if "chat_history" not in st.session_state:
    st.session_state["chat_history"] = []
if "upload_store_session_id" not in st.session_state:
    st.session_state["upload_store_session_id"] = uuid.uuid4().hex

st.markdown(
    "Search HR, onboarding, engineering, security, and product documentation."
)
source_indicator = st.empty()
st.divider()
search_status = st.empty()

st.markdown(
    """
    <style>
    div[data-testid="stFormSubmitButton"] button {
        background: transparent !important;
        color: #1f2937 !important;
        border: 2px solid #add8e6 !important;
    }
    div[data-testid="stFormSubmitButton"] button:hover {
        background: #f0f9ff !important;
        border-color: #87ceeb !important;
    }
    section[data-testid="stSidebar"] div[data-testid="stButton"] > button {
        background: transparent !important;
        color: #1f2937 !important;
        border: 2px solid #add8e6 !important;
    }
    section[data-testid="stSidebar"] div[data-testid="stButton"] > button:hover {
        background: #f0f9ff !important;
        border-color: #87ceeb !important;
    }
    .source-indicator {
        color: #1f7a3a;
        font-weight: 600;
    }
    .source-citations {
        color: #9299a1;
        font-size: 0.75rem;
        margin: 0.15rem 0 0;
        overflow-x: auto;
        white-space: nowrap;
    }
    </style>
    """,
    unsafe_allow_html=True
)

with st.sidebar.expander("Sample Questions", expanded=False):
    st.markdown("""
    • How many annual leaves are employees entitled to?

    • What is the WFH policy?

    • What are the password requirements?

    • How should Git branches be named?

    • What support is available in the Enterprise plan?
    """)

with st.sidebar.expander("Upload PDFs", expanded=False):
    uploaded_files = st.file_uploader(
        "Upload one or more PDFs",
        type=["pdf"],
        accept_multiple_files=True,
        key="pdf_uploads",
    )
    index_uploaded_files = st.button(
        "Index uploaded PDFs",
        disabled=not uploaded_files,
        key="index_uploaded_pdfs",
    )

    if index_uploaded_files:
        store_path = (
            PROJECT_ROOT
            / "temp_chroma_db"
            / st.session_state["upload_store_session_id"]
        )
        collection_name = f"uploads_{uuid.uuid4().hex}"
        files_to_index = [
            (uploaded_file.name, uploaded_file.getvalue())
            for uploaded_file in uploaded_files
        ]
        with st.spinner("Indexing uploaded PDFs..."):
            uploaded_store = build_uploaded_vector_store(
                files_to_index,
                store_path,
                collection_name,
            )

        previous_store = st.session_state.get("uploaded_vector_store")
        st.session_state["uploaded_vector_store"] = uploaded_store
        st.session_state["uploaded_pdf_names"] = [
            filename for filename, _ in files_to_index
        ]
        if previous_store is not None:
            previous_store.delete_collection()
        st.success(f"Indexed {len(files_to_index)} PDF(s).")

    upload_source_caption = st.empty()
    if "uploaded_vector_store" in st.session_state:
        if st.button("Use default documents", key="use_default_documents"):
            st.session_state["uploaded_vector_store"].delete_collection()
            del st.session_state["uploaded_vector_store"]
            del st.session_state["uploaded_pdf_names"]

    if "uploaded_vector_store" in st.session_state:
        upload_source_caption.caption(
            "Using uploaded PDFs: "
            + ", ".join(st.session_state["uploaded_pdf_names"])
        )
    else:
        upload_source_caption.caption(
            "Questions use the built-in document collection by default."
        )

if "uploaded_vector_store" in st.session_state:
    uploaded_pdf_names = st.session_state["uploaded_pdf_names"]
    pdf_label = "PDF" if len(uploaded_pdf_names) == 1 else "PDFs"
    active_source = (
        f"Using Uploaded {pdf_label}: {', '.join(uploaded_pdf_names)}"
    )
else:
    active_source = "Using Enterprise Knowledge Base (5 Documents)"
source_indicator.markdown(
    f'<div class="source-indicator">🟢 {html.escape(active_source)}</div>',
    unsafe_allow_html=True,
)

history_section = st.container()

with st.form("question_form", clear_on_submit=True, border=False):
    question = st.text_area(
        "Question",
        placeholder="Type your question here...",
        height=120,
        label_visibility="collapsed"
    )
    ask_column, clear_column = st.columns(2)
    with ask_column:
        ask_clicked = st.form_submit_button(
            "Ask", type="secondary", width="stretch"
        )
    with clear_column:
        clear_clicked = st.form_submit_button(
            "Clear history", type="secondary", width="stretch"
        )

if clear_clicked:
    st.session_state["chat_history"] = []
elif ask_clicked:
    if not question.strip():
        st.warning("Please enter a question.")
    else:
        with search_status.container():
            with st.spinner("Searching enterprise documents..."):
                answer, sources = ask_question_with_sources(
                    question.strip(),
                    st.session_state.get("uploaded_vector_store"),
                )

        st.session_state["chat_history"].append(
            {
                "question": question.strip(),
                "answer": answer,
                "sources": sources,
            }
        )

with history_section:
    if st.session_state["chat_history"]:
        for turn in st.session_state["chat_history"]:
            with st.chat_message("user"):
                st.markdown(turn["question"])
            with st.chat_message("assistant"):
                st.markdown(turn["answer"])
                sources = turn.get("sources", [])
                citation_text = (
                    "Sources Consulted: " + " • ".join(sources)
                    if sources
                    else "Sources Consulted: No source documents found"
                )
                st.markdown(
                    '<p class="source-citations">'
                    + html.escape(citation_text)
                    + "</p>",
                    unsafe_allow_html=True,
                )
