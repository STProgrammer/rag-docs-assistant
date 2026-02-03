from app.rag.ingest import ingest_documents
from app.rag.query import query_documents
from reportlab.pdfgen import canvas
from io import BytesIO


def test_ingest_and_query(tmp_path) -> None:
    chroma_dir = tmp_path / "chroma_db"
    result = ingest_documents(
        [("sample.md", b"# Title\n\nThis is a test document about cats.")],
        persist_directory=str(chroma_dir),
    )

    assert result["files"] == 1
    assert result["chunks"] >= 1
    assert chroma_dir.exists()

    matches = query_documents("cats", persist_directory=str(chroma_dir))
    assert len(matches) > 0


def test_ingest_pdf_page_numbers(tmp_path) -> None:
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer)
    pdf.drawString(72, 720, "Hello PDF page one.")
    pdf.showPage()
    pdf.save()

    chroma_dir = tmp_path / "chroma_db"
    result = ingest_documents(
        [("sample.pdf", buffer.getvalue())],
        persist_directory=str(chroma_dir),
    )

    assert result["files"] == 1
    assert result["chunks"] >= 1
    matches = query_documents("Hello PDF", persist_directory=str(chroma_dir))
    assert any(match[0].metadata.get("page_number") == 1 for match in matches)
