"""Streamlit user interface."""
import hashlib
import re

import streamlit as st
from dotenv import load_dotenv

from rulesqa.answer import REFUSAL, answer_question
from rulesqa.document import DocumentError, load_document
from rulesqa.llm import LLMError, make_llm
from rulesqa.retrieval import Index

load_dotenv()


def plain(text: str) -> str:
    """Show document and model text literally instead of as Markdown/LaTeX."""
    return re.sub(r"([\\`*_{}\[\]<>()#+\-.!|$~:])", r"\\\1", " ".join(text.split()))


def show(result, filename: str):
    if not result.found:
        st.warning(REFUSAL)
        st.markdown(f"**Source Document:** {plain(filename)}")
        if result.removed:
            st.caption("A draft answer was discarded because its citations failed verification.")
        return
    if result.conflicting:
        st.warning("The document contains conflicting information. Each version is shown "
                   "below with its source. Please confirm with HR.")
    if result.removed:
        st.warning("Part of the draft answer failed citation verification and was removed, "
                   "so this answer may be incomplete.")
    st.markdown("**Answer:** According to the company rules:")
    number = 0
    references = []
    for statement in result.statements:
        marks = ""
        for citation in statement.citations:
            number += 1
            references.append((number, citation))
            marks += f" **[{number}]**"
        st.markdown(f"- {plain(statement.text)}{marks}")
    st.markdown(f"**Source Document:** {plain(filename)}")
    st.markdown("**Citations:**")
    for n, citation in references:
        st.markdown(f"**[{n}]** {plain(citation.location)}")
    with st.expander("Supporting Evidence"):
        for n, citation in references:
            st.markdown(f"**[{n}]** {plain(citation.location)}")
            st.markdown(f"> “{plain(citation.quote)}”")


def main():
    st.set_page_config(page_title="Company Rules Q&A", page_icon="📘")
    st.title("📘 Company Rules Q&A")
    st.caption("Answers come only from the document you upload, with verified citations. "
               "Relevant passages are sent to the configured AI model service.")
    key = st.sidebar.text_input("API key (optional if set in .env)", type="password")
    upload = st.file_uploader("Upload company rules (PDF or DOCX)", type=["pdf", "docx"])
    if upload is None:
        st.session_state.clear()
        st.info("Upload a document to begin.")
        return

    data = upload.getvalue()
    doc_id = hashlib.sha256(upload.name.encode() + b"\0" + data).hexdigest()
    if st.session_state.get("doc_id") != doc_id:
        st.session_state.clear()     # never answer from a previous document
        try:
            with st.spinner("Reading and indexing the document..."):
                chunks, warnings = load_document(upload.name, data)
                st.session_state.update(index=Index(chunks), warnings=warnings, doc_id=doc_id)
        except DocumentError as exc:
            st.error(str(exc))
            return
        except Exception as exc:     # e.g. the embedding model failed to download
            st.error(f"Indexing failed ({exc.__class__.__name__}). The first run needs "
                     "internet access to download the embedding model.")
            return

    st.success(f"Processed {plain(upload.name)}: {len(st.session_state.index.chunks)} passages.")
    for warning in st.session_state.warnings:
        st.warning(warning)

    with st.form("ask"):
        question = st.text_input("Your question", placeholder="What is the office working time?",
                                 max_chars=500)
        asked = st.form_submit_button("Ask Question", type="primary")
    if asked:
        st.session_state.pop("result", None)
        if not question.strip():
            st.error("Enter a question.")
            return
        try:
            with st.spinner("Searching the document and checking citations..."):
                st.session_state.result = (question, answer_question(
                    question, st.session_state.index, make_llm(key.strip() or None)))
        except LLMError as exc:
            st.error(str(exc))
            return
    if "result" in st.session_state:
        asked_question, result = st.session_state.result
        st.divider()
        st.markdown(f"**Question:** {plain(asked_question)}")
        show(result, upload.name)


main()
