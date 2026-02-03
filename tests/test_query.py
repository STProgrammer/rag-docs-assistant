from types import SimpleNamespace

from app.rag.ingest import ingest_documents
from app.rag.query import answer_question
from app.rag.settings import settings


class FakeLLM:
    def invoke(self, _messages):
        return SimpleNamespace(content="Cats are mammals.")


def test_query_answerable(tmp_path, monkeypatch) -> None:
    chroma_dir = tmp_path / "chroma_db"
    ingest_documents(
        [("sample.md", b"Cats are mammals that purr.")],
        persist_directory=str(chroma_dir),
    )

    monkeypatch.setattr(settings, "min_score", 0.0)
    response = answer_question(
        "What are cats?",
        top_k=4,
        persist_directory=str(chroma_dir),
        llm=FakeLLM(),
    )

    assert response.answer != "I can’t find this in your documents."
    assert len(response.citations) >= 1


def test_query_refusal_when_empty(tmp_path) -> None:
    chroma_dir = tmp_path / "chroma_db"
    response = answer_question(
        "What is the capital of France?",
        top_k=4,
        persist_directory=str(chroma_dir),
        llm=FakeLLM(),
    )

    assert response.answer == "I can’t find this in your documents."
    assert response.citations == []
