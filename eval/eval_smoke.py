from __future__ import annotations

from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace

repo_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(repo_root))

from app.rag.ingest import ingest_documents
from app.rag.query import answer_question
from app.rag.settings import settings


class FakeLLM:
    def invoke(self, _messages):
        return SimpleNamespace(content="Answer based on provided context.")


def main() -> None:
    demo_dir = Path(__file__).resolve().parents[1] / "demo_docs"
    demo_files = sorted(demo_dir.glob("*.md"))
    if len(demo_files) != 3:
        raise RuntimeError("Expected exactly 3 demo markdown files.")

    with TemporaryDirectory(ignore_cleanup_errors=True) as tmpdir:
        payloads = [(path.name, path.read_bytes()) for path in demo_files]
        ingest_documents(payloads, persist_directory=tmpdir)

        answerable_questions = [
            "Which planet is the largest?",
            "What helps improve soil structure?",
            "What is AI?",
        ]
        original_min_score = settings.min_score
        try:
            settings.min_score = 0.0
            for question in answerable_questions:
                response = answer_question(
                    question,
                    top_k=4,
                    persist_directory=tmpdir,
                    llm=FakeLLM(),
                )
                assert response.citations, f"No citations for: {question}"
                for citation in response.citations:
                    assert citation.source in {p.name for p in demo_files}
                    assert citation.quote

            settings.min_score = 1.1
            unknown_questions = [
                "Who won the football game yesterday?",
                "What is the capital of Atlantis?",
            ]
            for question in unknown_questions:
                response = answer_question(
                    question,
                    top_k=4,
                    persist_directory=tmpdir,
                    llm=FakeLLM(),
                )
                assert response.answer == "I can’t find this in your documents."
                assert response.citations == []
        finally:
            settings.min_score = original_min_score


if __name__ == "__main__":
    main()
