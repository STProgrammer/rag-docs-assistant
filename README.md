# RAG Docs Assistant

Lightweight RAG demo with FastAPI + Streamlit, local ChromaDB persistence, and strict citation-based answering.

## Local Run (3 Commands)

1) `.\.venv\Scripts\Activate.ps1`
2) `python -m pip install -r requirements.txt`
3) `uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload`

In a second terminal:

```
streamlit run app/ui_streamlit.py
```

## Screenshots

- [Add screenshot: Streamlit ingest + query UI]
- [Add screenshot: answer with citations]

## Example Q/A

Q: What is the largest planet?

A: Jupiter is the largest planet in the solar system.

Sources: `space_planets.md` (page N/A)
