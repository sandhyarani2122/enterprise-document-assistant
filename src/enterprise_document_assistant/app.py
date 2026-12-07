import streamlit as st
from enterprise_document_assistant.complete_rag import (
    CHROMA_DB_PATH,
    ask_question,
    debug_info
)

st.set_page_config(
    page_title="Enterprise Document Assistant",
    page_icon="📚",
    layout="centered"
)

st.title("📚 Enterprise Document Assistant")

st.markdown(
    """
    Ask questions about:
    - HR Policies
    - Employee Onboarding
    - Engineering Standards
    - Security Policies
    - Product Documentation
    """
)
st.write(debug_info())
with st.sidebar:
    st.header("Sample Questions")

    st.markdown("""
    • How many annual leaves are employees entitled to?

    • What is the WFH policy?

    • What are the password requirements?

    • How should Git branches be named?

    • What support is available in the Enterprise plan?
    """)

question = st.text_area(
    "Question",
    placeholder="Type your question here...",
    height=120
)

if st.button("Ask", type="primary"):
    if not question.strip():
        st.warning("Please enter a question.")
    else:
        with st.spinner("Searching enterprise documents..."):
            answer = ask_question(question.strip())

        st.session_state["answer"] = answer
        

st.subheader("Answer")

answer = st.session_state.get("answer")

if answer:
    st.success(answer)
else:
    st.caption("Your answer will appear here.")
