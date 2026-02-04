import os

from fastapi import FastAPI, File, HTTPException, UploadFile

from app.rag.ingest import ingest_documents, reset_vector_store
from app.rag.query import answer_question
from app.rag.schemas import QueryRequest, QueryResponse
from app.rag.settings import settings


app = FastAPI()


@app.get("/health")
def health_check() -> dict:
    return {"status": "ok"}


@app.get("/settings")
def get_settings() -> dict:
    return {"min_score": settings.min_score}


@app.post("/ingest")
async def ingest(files: list[UploadFile] = File(...)) -> dict:
    if not files:
        raise HTTPException(status_code=400, detail="No files provided.")

    payloads: list[tuple[str, bytes]] = []
    for uploaded in files:
        name = uploaded.filename or ""
        extension = os.path.splitext(name)[1].lower()
        if extension not in {".txt", ".md", ".pdf"}:
            raise HTTPException(status_code=400, detail=f"Unsupported file: {name}")
        content = await uploaded.read()
        payloads.append((name, content))

    return ingest_documents(payloads)


@app.post("/query", response_model=QueryResponse)
def query(request: QueryRequest) -> QueryResponse:
    return answer_question(request.question, top_k=request.top_k)


@app.post("/reset")
def reset() -> dict:
    try:
        return reset_vector_store()
    except OSError as exc:
        raise HTTPException(status_code=500, detail=f"Reset failed: {exc}") from exc
