Project title (max 70 chars): RAG Docs Assistant (FastAPI + Streamlit + ChromaDB)
Your role (max 100 chars): Full-stack Python Developer | RAG, FastAPI, Streamlit, ChromaDB
Project description (max 600 chars): End-to-end demo RAG app with FastAPI + Streamlit. Upload TXT/MD/PDF docs, chunk + embed them into a persistent local ChromaDB index, then ask questions via an API-backed UI. Answers are gated by a relevance threshold and always return citations (source file, page number, chunk quote); if info isn't in the docs, the assistant refuses to answer.
Skills and deliverables (max 5 tags): Python, FastAPI, Streamlit, LangChain, ChromaDB

---

# RAG Docs Assistant (Demo Project)

A compact Retrieval-Augmented Generation (RAG) demo that answers strictly from your documents and returns citations (or refuses when the info isn't present).

## Highlights

- Upload/ingest `.md`, `.txt`, `.pdf` (PDF citations include page numbers)
- Chunking + embeddings into persistent local ChromaDB (`chroma_db/`)
- Top-K retrieval with a `MIN_SCORE` relevance gate
- Streamlit UI + FastAPI endpoints (`/ingest`, `/query`, `/reset`)

## Stack

Python, FastAPI, Streamlit, LangChain, ChromaDB, PyPDF, Pytest.

## Run locally

1. `python -m pip install -r requirements.txt`
2. `uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload`
3. `streamlit run app/ui_streamlit.py`

Optional: set `OPENAI_API_KEY` to use OpenAI embeddings/model; otherwise it falls back to deterministic local hash embeddings for demos.
