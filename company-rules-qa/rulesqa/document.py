"""Read PDF/DOCX files and split them into chunks that remember where they came from."""
import io
import re
from dataclasses import dataclass, field

import docx
from docx.table import Table
from pypdf import PdfReader

MAX_BYTES = 20 * 1024 * 1024
CHUNK_SIZE = 800   # characters; fits inside the embedding model's 256-token window
OVERLAP = 150

NUMBERED = re.compile(r"^(\d{1,2}[.)]|\d{1,2}(\.\d{1,2})+[.)]?)\s+[A-Z][^.;:!?]*$")
NAMED = re.compile(r"^(section|article|chapter|part|annexure|appendix)\s+[\dIVXA-Z]+\b", re.I)


class DocumentError(Exception):
    """A problem with the uploaded file, worded for the end user."""


@dataclass
class Chunk:
    text: str
    page: int | None          # physical PDF page (1-based); None for DOCX
    section: str | None
    page_label: str | None = None   # printed page number, if it differs
    spans: list = field(default_factory=list)  # DOCX: (start, end, "paragraph 4")

    def location(self, start: int, end: int) -> str:
        """Human-readable reference for text[start:end]."""
        parts = []
        if self.page is not None:
            label = f" (printed page {self.page_label})" if self.page_label else ""
            parts.append(f"Page {self.page}{label}")
        parts.append(f"Section: {self.section}" if self.section else "Section: not identified")
        refs = [ref for s, e, ref in self.spans if s < end and e > start]
        if refs:
            parts.append(refs[0] if len(refs) == 1 else f"{refs[0]} to {refs[-1]}")
        return ", ".join(parts)


def is_heading(line: str) -> bool:
    line = line.strip()
    if not 3 <= len(line) <= 80:
        return False
    if NAMED.match(line):
        return not line.endswith((".", ";", ","))
    if NUMBERED.match(line):
        return len(line.split()) <= 10
    return line[0].isalpha() and line.isupper() and sum(c.isalpha() for c in line) >= 4 and not line.endswith(".")


def _split(text: str):
    """Yield (start, end) windows with overlap, cutting at sentence or word boundaries."""
    start = 0
    while start < len(text):
        end = min(start + CHUNK_SIZE, len(text))
        if end < len(text):
            window = text[start:end]
            cut = max(window.rfind(". "), window.rfind("\n"))
            if cut < CHUNK_SIZE // 2:
                cut = window.rfind(" ")
            if cut > 0:
                end = start + cut + 1
        yield start, end
        if end >= len(text):
            return
        nxt = max(end - OVERLAP, start + 1)
        space = text.find(" ", nxt, end)
        start = space + 1 if space != -1 else nxt


def _make_chunks(blocks, page, section, page_label=None):
    """blocks: list of (text, reference or None) sharing one page and section."""
    text, spans = "", []
    for block, ref in blocks:
        if text:
            text += "\n"
        if ref:
            spans.append((len(text), len(text) + len(block), ref))
        text += block
    out = []
    for s, e in _split(text):
        local = [(max(a - s, 0), min(b - s, e - s), r) for a, b, r in spans if a < e and b > s]
        if text[s:e].strip():
            out.append(Chunk(text[s:e], page, section, page_label, local))
    return out


def _load_pdf(data: bytes):
    reader = PdfReader(io.BytesIO(data))
    if reader.is_encrypted and not reader.decrypt(""):
        raise DocumentError("This PDF is password-protected. Upload an unprotected copy.")
    labels = reader.page_labels
    chunks, empty, section = [], [], None
    for number, page in enumerate(reader.pages, 1):
        lines = [l.strip() for l in (page.extract_text() or "").splitlines() if l.strip()]
        if not lines:
            empty.append(number)
            continue
        label = labels[number - 1] if labels[number - 1] != str(number) else None
        buffer = []
        for line in lines:
            if is_heading(line):
                if buffer:
                    chunks += _make_chunks(buffer, number, section, label)
                    buffer = []
                section = line
            buffer.append((line, None))
        chunks += _make_chunks(buffer, number, section, label)
    warnings = []
    if empty and chunks:
        warnings.append("No text could be read from page(s) "
                        f"{', '.join(map(str, empty))} (possibly scanned images). "
                        "Answers will not cover them.")
    return chunks, warnings


def _load_docx(data: bytes):
    document = docx.Document(io.BytesIO(data))
    chunks, buffer, section = [], [], None
    para_no = table_no = 0

    def flush():
        nonlocal buffer
        if buffer:
            chunks.extend(_make_chunks(buffer, None, section))
            buffer = []

    for item in document.iter_inner_content():
        if isinstance(item, Table):
            table_no += 1
            for row_no, row in enumerate(item.rows, 1):
                cells = []
                for cell in row.cells:        # merged cells repeat; keep one copy
                    value = cell.text.strip()
                    if value and (not cells or cells[-1] != value):
                        cells.append(value)
                if cells:
                    buffer.append((" | ".join(cells), f"table {table_no} row {row_no}"))
            continue
        text = item.text.strip()
        if not text:
            continue
        para_no += 1
        style = item.style.name if item.style is not None else ""
        bold = bool(item.runs) and all(r.bold for r in item.runs if r.text.strip())
        if style.startswith(("Heading", "Title")) or is_heading(text) or (
                bold and len(text) <= 80 and not text.endswith(".")):
            flush()
            section = text
        buffer.append((text, f"paragraph {para_no}"))
    flush()
    return chunks, []


def load_document(filename: str, data: bytes):
    """Return (chunks, warnings). Raises DocumentError for unusable files."""
    if not data:
        raise DocumentError("The file is empty.")
    if len(data) > MAX_BYTES:
        raise DocumentError("The file is larger than 20 MB.")
    ext = filename.lower().rsplit(".", 1)[-1]
    loader = {"pdf": _load_pdf, "docx": _load_docx}.get(ext)
    if loader is None:
        raise DocumentError("Unsupported file type. Upload a PDF or DOCX file.")
    try:
        chunks, warnings = loader(data)
    except DocumentError:
        raise
    except Exception as exc:
        raise DocumentError(f"Could not read this {ext.upper()} file. It may be damaged "
                            "or not really that format.") from exc
    if not chunks:
        raise DocumentError("No readable text was found. Scanned or image-only documents "
                            "need OCR before uploading.")
    return chunks, warnings
