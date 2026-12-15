"""Offline tests use real parsing and retrieval with a scripted stand-in for the LLM,
so they test this code's behaviour, not a model's. Live tests need LLM_API_KEY."""
import io
import os
import sys
from pathlib import Path

import docx
import pytest
from dotenv import load_dotenv
from pypdf import PdfReader, PdfWriter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
load_dotenv(ROOT / ".env")

from rulesqa.answer import answer_question, locate
from rulesqa.document import DocumentError, is_heading, load_document
from rulesqa.llm import LLMError, make_llm, parse_json
from rulesqa.retrieval import Index

PDF = ROOT / "samples" / "sample_handbook.pdf"
DOCX = ROOT / "samples" / "sample_handbook.docx"
OFFICE = "Office staff work from 9:15 AM to 6:15 PM, Monday to Friday."
SHIFT = "the first shift runs from 6:00 AM to 2:00 PM"
QUESTION = "What is the office working time?"


@pytest.fixture(scope="module", params=[PDF, DOCX], ids=["pdf", "docx"])
def index(request):
    return Index(load_document(request.param.name, request.param.read_bytes())[0])


def scripted(wanted, supported=True, answerable=True):
    """wanted: [(statement, quote)]. Cites whichever passage really holds each quote."""
    calls = []

    def llm(system, user):
        calls.append(user)
        if len(calls) > 1:
            return {"results": [{"id": i, "supported": supported}
                                for i in range(1, len(wanted) + 1)]}
        passages = user.split("[Passage ")[1:]
        statements = []
        for text, quote in wanted:
            number = next((int(p.split("]")[0]) for p in passages
                           if quote.split()[0] in p and locate(quote, p)), 1)
            statements.append({"text": text, "evidence": [{"passage": number, "quote": quote}]})
        return {"answerable": answerable, "conflicting": False, "statements": statements}

    llm.calls = calls
    return llm


# Test 1: answer available
def test_answer_available(index):
    result = answer_question(QUESTION, index, scripted(
        [("Office staff work from 9:15 AM to 6:15 PM.", OFFICE)]))
    citation = result.statements[0].citations[0]
    assert citation.quote == OFFICE
    assert "3. Office Working Hours" in citation.location


# Test 2 and 5: unavailable / unrelated
@pytest.mark.parametrize("question", [
    "What is the company's international travel allowance?", "Who won the 2022 World Cup?"])
def test_refusal(index, question):
    llm = scripted([], answerable=False)
    assert not answer_question(question, index, llm).found
    assert len(llm.calls) == 1


# Test 3: citation verification
def test_page_really_contains_quote():
    result = answer_question(QUESTION, Index(load_document(PDF.name, PDF.read_bytes())[0]),
                             scripted([("Office hours are 9:15 AM to 6:15 PM.", OFFICE)]))
    citation = result.statements[0].citations[0]
    assert citation.location.startswith("Page 2,")
    page_text = PdfReader(PDF).pages[1].extract_text()
    assert locate(citation.quote, page_text)


def test_docx_paragraph_reference_is_exact():
    result = answer_question(QUESTION, Index(load_document(DOCX.name, DOCX.read_bytes())[0]),
                             scripted([("Office hours are 9:15 AM to 6:15 PM.", OFFICE)]))
    location = result.statements[0].citations[0].location
    paragraphs = [p.text for p in docx.Document(str(DOCX)).paragraphs if p.text.strip()]
    number = int(location.rsplit("paragraph ", 1)[1])
    assert paragraphs[number - 1] == OFFICE
    assert "Page" not in location


@pytest.mark.parametrize("text,quote", [
    ("Office hours are 9:00 AM to 5:00 PM.", "Office staff work from 9:00 AM to 5:00 PM."),
    ("Office hours are 8:00 AM to 6:15 PM.", OFFICE),            # wrong number, real quote
])
def test_fabrication_is_rejected(index, text, quote):
    result = answer_question(QUESTION, index, scripted([(text, quote)]))
    assert not result.found and result.removed == 1


def test_unsupported_by_verifier_is_rejected(index):
    result = answer_question(QUESTION, index, scripted(
        [("Everyone works from 9:15 AM to 6:15 PM.", OFFICE)], supported=False))
    assert not result.found


def test_locate_respects_boundaries():
    assert locate("9:30 AM to 5 PM", "Hours: 19:30 AM to 5 PM") is None
    assert locate("work from  9 to 5", "Staff WORK\nfrom 9 to 5 daily") is not None


# Test 4: multiple relevant passages
def test_multiple_schedules_retrieved_and_cited(index):
    retrieved = " ".join(c.text for c in index.search("What are the working hours?"))
    assert "9:15 AM" in retrieved and "first shift" in retrieved
    result = answer_question("What are the working hours?", index, scripted([
        ("Office staff work 9:15 AM to 6:15 PM.", OFFICE),
        ("The factory first shift runs 6:00 AM to 2:00 PM.", SHIFT)]))
    locations = [s.citations[0].location for s in result.statements]
    assert len(locations) == 2 and "Shift" in locations[1]


def test_retrieval_in_a_larger_document():
    """Filler sections force retrieval to actually choose."""
    document = docx.Document()
    for i in range(30):
        document.add_heading(f"Policy {i}", level=1)
        document.add_paragraph(f"Policy {i} covers stationery requests, parking permits "
                               "and the safe storage of office equipment.")
    document.add_heading("Timings", level=1)
    document.add_paragraph("Employees are expected at their desks from 10 AM until 7 PM.")
    buffer = io.BytesIO()
    document.save(buffer)
    chunks = load_document("big.docx", buffer.getvalue())[0]
    top = Index(chunks).search(QUESTION)
    assert len(top) < len(chunks)
    assert any("10 AM until 7 PM" in c.text for c in top)


@pytest.mark.parametrize("line,expected", [
    ("3. Office Working Hours", True), ("4.2 Shift Timings", True), ("LEAVE POLICY", True),
    ("6 PM on Saturdays", False), ("9:00 AM - 6:00 PM", False), ("10 Days of leave", False)])
def test_heading_detection(line, expected):
    assert is_heading(line) is expected


def test_malformed_model_output_is_refused(index):
    llm = lambda system, user: {"answerable": True, "statements": 5}
    assert not answer_question(QUESTION, index, llm).found


def test_long_text_is_chunked_with_overlap():
    document = docx.Document()
    document.add_paragraph(" ".join(f"Sentence number {i} is here." for i in range(200)))
    buffer = io.BytesIO()
    document.save(buffer)
    chunks = load_document("long.docx", buffer.getvalue())[0]
    assert len(chunks) > 1 and all(len(c.text) <= 800 for c in chunks)
    assert chunks[1].text[:40] in chunks[0].text


def test_docx_table_rows():
    document = docx.Document()
    table = document.add_table(rows=1, cols=2)
    table.rows[0].cells[0].text, table.rows[0].cells[1].text = "Office", "9 AM to 6 PM"
    buffer = io.BytesIO()
    document.save(buffer)
    chunk = load_document("t.docx", buffer.getvalue())[0][0]
    assert chunk.text == "Office | 9 AM to 6 PM"
    assert "table 1 row 1" in chunk.location(0, len(chunk.text))


def _blank_pdf(password=None):
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    if password:
        writer.encrypt(password)
    buffer = io.BytesIO()
    writer.write(buffer)
    return buffer.getvalue()


@pytest.mark.parametrize("name,data,message", [
    ("a.pdf", b"", "empty"), ("a.txt", b"hi", "Unsupported"),
    ("a.pdf", b"not a pdf", "Could not read"), ("a.docx", b"not a docx", "Could not read"),
    ("a.pdf", _blank_pdf(), "No readable text"),
    ("a.pdf", _blank_pdf("secret"), "password"),
])
def test_bad_files(name, data, message):
    with pytest.raises(DocumentError, match=message):
        load_document(name, data)


def test_llm_errors(monkeypatch):
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    with pytest.raises(LLMError, match="No API key"):
        make_llm()
    monkeypatch.setenv("LLM_BASE_URL", "http://127.0.0.1:9/v1")
    with pytest.raises(LLMError, match="Could not reach"):
        make_llm("dummy")("s", "u")
    with pytest.raises(LLMError, match="unreadable"):
        parse_json("sorry, no")
    assert parse_json('```json\n{"a": 1}\n```') == {"a": 1}


# Live end-to-end tests of the five scenarios with a real model
live = pytest.mark.skipif(not os.getenv("LLM_API_KEY"), reason="LLM_API_KEY not set")


@live
@pytest.mark.parametrize("question", [QUESTION, "What are the working hours for all employees?"])
def test_live_answer(index, question):
    result = answer_question(question, index, make_llm())
    text = " ".join(s.text for s in result.statements)
    assert "9:15" in text and "6:15" in text
    if "all employees" in question:
        assert "6:00" in text and "10:00" in text


@live
@pytest.mark.parametrize("question", [
    "What is the company's international travel allowance?", "Who won the 2022 World Cup?"])
def test_live_refusal(index, question):
    assert not answer_question(question, index, make_llm()).found
