---
title: Marvel Embedding Intelligence Lab
emoji: 🛡️
colorFrom: red
colorTo: yellow
sdk: static
pinned: false
---

# EMBEDDING INTELLIGENCE LAB
*Semantic Intelligence System*

A text embedding application built with Sentence Transformers and Gradio.

## Key Features
- Text Embedding Generator with vector preview, full vector and JSON export
- Similarity Scanner with an Arc Reactor gauge and interpretation
- Semantic Search over TXT, PDF, DOCX and CSV files
- Document Embedding Studio with chunking, JSON and CSV export
- Vector Space Explorer with PCA scatter plot and similarity heatmap
- Batch Embedding and Export Center

## Technologies
Python · Google Colab · Sentence Transformers · Gradio · Plotly · scikit-learn · NumPy · Pandas · PyPDF · python-docx

## Embedding Model
[`sentence-transformers/all-MiniLM-L6-v2`](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2), producing 384-dimensional vectors.

## Screenshots
Add screenshots here after running the app, for example `![Search](screenshots/search.png)`.

## Links
- [Launch Interactive Application](https://bfd9a00e4dfadc63e5.gradio.live/)
- [Open Google Colab Notebook](https://bfd9a00e4dfadc63e5.gradio.live/)

## How to Use
1. Open the Colab notebook and run both cells (install, then the app).
2. Copy the public Gradio link printed at the end and paste it above.
3. Explore each tab. Upload TXT, PDF, DOCX or CSV files in Semantic Search and Document Studio.

## Limitations and Deployment
- The live demo runs in Google Colab. It works only while the Colab runtime is active.
- The Gradio share link is temporary.
- Similarity scores are model estimates, not absolute measures of truth.
- Scanned PDFs without a text layer need OCR first.