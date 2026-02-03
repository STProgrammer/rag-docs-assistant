from langchain_core.documents import Document
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from openai import OpenAIError, RateLimitError

from app.rag.ingest import get_vector_store
from app.rag.prompts import SYSTEM_PROMPT
from app.rag.settings import settings
from app.rag.schemas import QueryResponse, Citation


def query_documents(
    question: str,
    *,
    persist_directory: str | None = None,
    k: int = 4,
) -> list[tuple[Document, float]]:
    vector_store = get_vector_store(persist_directory=persist_directory)
    return vector_store.similarity_search_with_relevance_scores(question, k=k)


def _build_citations(results: list[tuple[Document, float]]) -> list[Citation]:
    citations: list[Citation] = []
    for doc, _score in results:
        quote = " ".join(doc.page_content.split())
        if not quote:
            continue
        citations.append(
            Citation(
                source=str(doc.metadata.get("source", "")),
                page_number=doc.metadata.get("page_number"),
                chunk_id=str(doc.metadata.get("chunk_id", "")),
                quote=quote[:300],
            )
        )
    return citations


def _refusal_response(
    message: str = "I can’t find this in your documents.",
) -> QueryResponse:
    return QueryResponse(
        answer=message,
        citations=[],
        confidence=0.0,
    )


def answer_question(
    question: str,
    *,
    top_k: int = 4,
    persist_directory: str | None = None,
    llm: ChatOpenAI | None = None,
) -> QueryResponse:
    results = query_documents(question, persist_directory=persist_directory, k=top_k)
    if not results:
        return _refusal_response()

    best_score = results[0][1]
    if best_score < settings.min_score:
        return _refusal_response()

    citations = _build_citations(results)
    if not citations:
        return _refusal_response()

    context_blocks = []
    for doc, _score in results:
        source = doc.metadata.get("source", "unknown")
        page = doc.metadata.get("page_number")
        context_blocks.append(
            f"Source: {source} | Page: {page}\n{doc.page_content}".strip()
        )
    context = "\n\n".join(context_blocks)

    llm = llm or ChatOpenAI(
        model=settings.openai_model,
        api_key=settings.openai_api_key,
        temperature=0,
    )
    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=f"Question: {question}\n\nContext:\n{context}"),
    ]
    try:
        response = llm.invoke(messages)
        answer = response.content.strip()
    except RateLimitError:
        return _refusal_response(
            "I can’t answer right now due to API quota limits."
        )
    except OpenAIError:
        return _refusal_response(
            "I can’t answer right now due to an upstream error."
        )
    if not answer:
        return _refusal_response()

    # Clamp best score to [0, 1] for a simple confidence heuristic.
    confidence = max(0.0, min(1.0, float(best_score)))
    return QueryResponse(answer=answer, citations=citations, confidence=confidence)
