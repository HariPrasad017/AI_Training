# Company Rules Q&A

Upload a company handbook (PDF or DOCX), ask a question, and get an answer taken only from that
document, with the filename, page/section and the exact supporting text.

## Requirements
- Python 3.10 or newer
- An API key for an OpenAI-compatible model. The default is Google Gemini, which has a free
  tier (https://aistudio.google.com). A local Ollama model also works (see `.env.example`).
- Internet on first run: the embedding model (about 90 MB) is downloaded from Hugging Face.

## Install and run

Windows (PowerShell):
```powershell
cd company-rules-qa
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
copy .env.example .env          # then put your key after LLM_API_KEY=
.venv\Scripts\python -m streamlit run app.py
```

macOS / Linux:
```bash
cd company-rules-qa
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
cp .env.example .env            # then put your key after LLM_API_KEY=
.venv/bin/python -m streamlit run app.py
```

Open http://localhost:8501 and try `samples/sample_handbook.pdf` (a fictional company).

## Test
```bash
.venv/bin/python -m pip install -r requirements-dev.txt     # Windows: .venv\Scripts\python
.venv/bin/python -m pytest -rs
```
Offline tests use a scripted stand-in for the model. The tests named `test_live_*` call the real
model and run only when `LLM_API_KEY` is set.

## Project structure
```
app.py                  Streamlit interface
rulesqa/document.py     PDF/DOCX reading, section detection, chunking
rulesqa/retrieval.py    Embeddings, FAISS + BM25 hybrid search
rulesqa/llm.py          Model API client and error messages
rulesqa/answer.py       Grounded answering and citation verification
samples/                Fictional handbook and its generator
tests/test_qa.py        Tests
```

## How grounding works
1. The top 8 passages are retrieved (semantic + keyword), so several schedules can be compared.
2. The model must return each statement with a word-for-word quote and the passage it came from.
3. Code rejects a statement if a quote is not really in that passage, or if a number in the
   statement is not in the quote or section heading.
4. A second model call rejects statements the evidence does not support.
5. Page, section and paragraph references are taken from the parsed file, never from the model.
   The evidence shown is copied from the document.
6. If nothing survives: "The uploaded document does not contain sufficient information to answer
   this question."

## Limitations
- These checks greatly reduce wrong answers but cannot guarantee none. Step 4 and the detection
  of conflicts and multiple schedules depend on the model. Confirm important rules in the source.
- Scanned PDFs need OCR first. Text inside images, DOCX headers/footers and text boxes is not read.
- DOCX has no fixed pages, so citations use section and paragraph or table row. Paragraph numbers
  count non-empty body paragraphs.
- PDF page numbers are the file's page position; a differing printed number is also shown.
- Section headings are detected by heuristics (numbering, capitals, Word heading styles) and can be
  missed or misread. Multi-column PDFs may extract out of order.
- A sentence split across two PDF pages has to be quoted in two parts and may be rejected.
- The retrieval model is English-focused.
- Retrieved passages are sent to your model provider. Check its data-use terms before uploading a
  confidential handbook (free tiers may differ from paid ones), or use Ollama.
