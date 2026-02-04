from pathlib import Path

import requests
import streamlit as st


st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');

:root {
  --bg: #0b0f14;
  --panel: #121822;
  --panel-2: #0f151e;
  --text: #e8edf4;
  --muted: #a3afbf;
  --brand: #5eead4;
  --brand-2: #38bdf8;
  --border: #1e2a3a;
  --shadow: 0 10px 30px rgba(0,0,0,0.35);
}

html, body, [class*="css"]  {
  font-family: 'Manrope', system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
}

.stApp {
  background: radial-gradient(1200px 600px at 20% -10%, #132033 0%, transparent 60%),
              radial-gradient(900px 500px at 90% 0%, #0f2a33 0%, transparent 60%),
              var(--bg);
  color: var(--text);
}

.app-header {
  padding: 24px 8px 12px 8px;
}

.app-title {
  font-size: 32px;
  font-weight: 800;
  letter-spacing: -0.02em;
  margin: 0;
}

.app-subtitle {
  color: var(--muted);
  margin-top: 6px;
}

.panel {
  background: linear-gradient(180deg, rgba(18,24,34,0.95), rgba(14,19,27,0.95));
  border: 1px solid var(--border);
  border-radius: 16px;
  padding: 18px 18px 14px 18px;
  box-shadow: var(--shadow);
  margin-bottom: 16px;
}

.panel h3 {
  margin: 0 0 8px 0;
  font-size: 18px;
}

.muted {
  color: var(--muted);
}

.badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 10px;
  border-radius: 999px;
  background: rgba(56, 189, 248, 0.15);
  border: 1px solid rgba(56, 189, 248, 0.3);
  color: var(--text);
  font-size: 12px;
  font-weight: 600;
}

.progress {
  height: 6px;
  background: #0c121a;
  border-radius: 999px;
  border: 1px solid var(--border);
  overflow: hidden;
  margin-top: 8px;
}

.progress > span {
  display: block;
  height: 100%;
  background: linear-gradient(90deg, var(--brand), var(--brand-2));
  width: var(--progress);
  transition: width 0.3s ease;
}

.chat-wrap {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.bubble {
  max-width: 90%;
  padding: 12px 14px;
  border-radius: 14px;
  border: 1px solid var(--border);
  background: var(--panel-2);
  line-height: 1.5;
}

.bubble.user {
  align-self: flex-end;
  background: linear-gradient(180deg, rgba(56,189,248,0.18), rgba(14,19,27,0.95));
  border-color: rgba(56,189,248,0.35);
}

.bubble.assistant {
  align-self: flex-start;
  background: linear-gradient(180deg, rgba(94,234,212,0.12), rgba(14,19,27,0.95));
  border-color: rgba(94,234,212,0.35);
}

.sources-grid {
  display: grid;
  gap: 10px;
}

.source-card {
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 10px 12px;
  background: #0c121a;
}

.source-title {
  font-weight: 700;
  font-size: 13px;
}

.source-quote {
  color: var(--muted);
  font-size: 12px;
  margin-top: 6px;
  white-space: pre-wrap;
}

button[kind="primary"] {
  background: linear-gradient(90deg, var(--brand), var(--brand-2)) !important;
  border: none !important;
  color: #0b0f14 !important;
  font-weight: 700 !important;
  transition: transform 0.1s ease, box-shadow 0.2s ease;
  box-shadow: 0 6px 16px rgba(56, 189, 248, 0.25);
}

button[kind="primary"]:hover {
  transform: translateY(-1px);
  box-shadow: 0 10px 24px rgba(56, 189, 248, 0.35);
}

button[kind="secondary"] {
  background: #ffffff !important;
  border: 1px solid var(--border) !important;
  color: #0b0f14 !important;
  font-weight: 600 !important;
}

button[kind="secondary"]:hover {
  background: #e9eef5 !important;
  color: #0b0f14 !important;
}

button:focus-visible {
  outline: 2px solid var(--brand-2);
  outline-offset: 2px;
}
</style>
    """,
    unsafe_allow_html=True,
)


st.set_page_config(page_title="RAG Docs Assistant", layout="centered")
st.markdown(
    """
<div class="app-header">
  <div class="app-title">RAG Docs Assistant (Demo Project)</div>
  <div class="app-subtitle">Upload, ingest, and ask questions with strict citations.</div>
</div>
    """,
    unsafe_allow_html=True,
)

status_text = "unknown"
error_text = None

try:
    response = requests.get("http://localhost:8000/health", timeout=5)
    response.raise_for_status()
    payload = response.json()
    status_text = payload.get("status", "unknown")
except requests.RequestException as exc:
    error_text = str(exc)

st.markdown(
    f"""
<div class="panel">
  <h3>Backend Status</h3>
  <div class="muted">Status: <strong>{status_text}</strong></div>
</div>
    """,
    unsafe_allow_html=True,
)

backend_error = st.empty()
if error_text:
    backend_error.error(f"Health check failed: {error_text}")

min_score = None
try:
    settings_response = requests.get("http://localhost:8000/settings", timeout=5)
    settings_response.raise_for_status()
    min_score = settings_response.json().get("min_score")
except requests.RequestException:
    min_score = None

st.markdown("<div class='panel'>", unsafe_allow_html=True)
st.subheader("Ingest Documents")
uploaded_files = st.file_uploader(
    "Upload .txt, .md, or .pdf files",
    type=["txt", "md", "pdf"],
    accept_multiple_files=True,
    key="ingest_files",
)
ingest_feedback = st.empty()

if st.button("Ingest", key="ingest_button"):
    ingest_feedback.empty()
    if not uploaded_files:
        ingest_feedback.warning("Please upload at least one .pdf, .txt or .md file.")
    else:
        files_payload = []
        for uploaded in uploaded_files:
            files_payload.append(
                (
                    "files",
                    (uploaded.name, uploaded.getvalue(), uploaded.type or "text/plain"),
                )
            )

        try:
            response = requests.post(
                "http://localhost:8000/ingest", files=files_payload, timeout=30
            )
            response.raise_for_status()
            with ingest_feedback.container():
                st.success("Ingestion complete.")
                st.json(response.json())
        except requests.RequestException as exc:
            ingest_feedback.error(f"Ingest failed: {exc}")

if st.button("Load demo docs", type="primary", key="load_demo_docs_button"):
    ingest_feedback.empty()
    demo_dir = Path(__file__).resolve().parents[1] / "demo_docs"
    demo_files = sorted(demo_dir.glob("*.md"))
    if not demo_files:
        ingest_feedback.warning("No demo docs found.")
    else:
        files_payload = []
        for path in demo_files:
            files_payload.append(
                (
                    "files",
                    (path.name, path.read_bytes(), "text/markdown"),
                )
            )
        try:
            response = requests.post(
                "http://localhost:8000/ingest", files=files_payload, timeout=30
            )
            response.raise_for_status()
            with ingest_feedback.container():
                st.success("Demo docs ingested.")
                st.json(response.json())
        except requests.RequestException as exc:
            ingest_feedback.error(f"Demo ingest failed: {exc}")

st.divider()
st.caption("Reset removes all previously uploaded documents from the local vector store.")
if st.button("Reset data", key="reset_data_button"):
    ingest_feedback.empty()
    try:
        response = requests.post("http://localhost:8000/reset", timeout=10)
        response.raise_for_status()
        with ingest_feedback.container():
            st.success("Data reset complete.")
            st.json(response.json())
    except requests.RequestException as exc:
        ingest_feedback.error(f"Reset failed: {exc}")
st.markdown("</div>", unsafe_allow_html=True)

st.markdown("<div class='panel'>", unsafe_allow_html=True)
st.subheader("Ask a Question")
score_label = f"{min_score}" if min_score is not None else "unavailable"
st.caption(f"MIN_SCORE: {score_label}")

with st.form("query_form", clear_on_submit=False):
    question = st.text_input("Question", key="query_question")
    top_k = st.slider("Top K", min_value=1, max_value=10, value=4, key="query_top_k")
    submitted = st.form_submit_button("Query", type="primary", key="query_submit")

if submitted:
    if not question.strip():
        st.warning("Please enter a question.")
    else:
        try:
            with st.spinner("Querying..."):
                response = requests.post(
                    "http://localhost:8000/query",
                    json={"question": question, "top_k": top_k},
                    timeout=60,
                )
            response.raise_for_status()
            payload = response.json()
            citations = payload.get("citations", [])
            if not citations:
                st.error(payload.get("answer", "I canâ€™t find this in your documents."))
            else:
                confidence = float(payload.get("confidence", 0.0))
                st.markdown(
                    f"""
<div class="chat-wrap">
  <div class="bubble user">{question}</div>
  <div class="bubble assistant">{payload.get("answer", "")}</div>
</div>
<div style="margin-top: 10px;">
  <span class="badge">Confidence {confidence:.2f}</span>
  <div class="progress" style="--progress: {min(1.0, max(0.0, confidence)) * 100:.0f}%;">
    <span></span>
  </div>
</div>
                    """,
                    unsafe_allow_html=True,
                )

                with st.expander("Sources", expanded=True):
                    st.markdown("<div class='sources-grid'>", unsafe_allow_html=True)
                    for citation in citations:
                        source = citation.get("source", "")
                        page_number = citation.get("page_number")
                        quote = citation.get("quote", "")
                        page_label = f" Â· page {page_number}" if page_number else ""
                        st.markdown(
                            f"""
<div class="source-card">
  <div class="source-title">{source}{page_label}</div>
  <div class="source-quote">{quote}</div>
</div>
                            """,
                            unsafe_allow_html=True,
                        )
                    st.markdown("</div>", unsafe_allow_html=True)
        except requests.RequestException as exc:
            st.error(f"Query failed: {exc}")
st.markdown("</div>", unsafe_allow_html=True)
