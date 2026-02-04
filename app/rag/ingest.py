import hashlib
import os
from io import BytesIO
from typing import List, Sequence

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader

from app.rag.settings import settings


class SimpleHashEmbeddings(Embeddings):
    def __init__(self, dim: int = 64) -> None:
        self.dim = dim

    def _hash_text(self, text: str) -> List[float]:
        digest = hashlib.blake2b(text.encode("utf-8"), digest_size=self.dim).digest()
        vector = [byte / 255.0 for byte in digest]
        norm = sum(value * value for value in vector) ** 0.5
        if norm == 0:
            return vector
        return [value / norm for value in vector]

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        return [self._hash_text(text) for text in texts]

    def embed_query(self, text: str) -> List[float]:
        return self._hash_text(text)


def get_vector_store(persist_directory: str | None = None) -> Chroma:
    directory = persist_directory or settings.chroma_dir
    os.makedirs(directory, exist_ok=True)
    if settings.openai_api_key:
        embeddings = OpenAIEmbeddings(
            api_key=settings.openai_api_key,
            model=settings.openai_embeddings_model,
        )
    else:
        embeddings = SimpleHashEmbeddings()
    return Chroma(
        collection_name="rag_docs",
        embedding_function=embeddings,
        persist_directory=directory,
        collection_metadata={"hnsw:space": "cosine"},
    )


def ingest_documents(
    file_payloads: Sequence[tuple[str, bytes]],
    persist_directory: str | None = None,
) -> dict:
    """Ingest TXT/MD file contents into the persisted Chroma store."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
    )
    documents: list[Document] = []

    for filename, content in file_payloads:
        extension = os.path.splitext(filename)[1].lower()
        if extension == ".pdf":
            reader = PdfReader(BytesIO(content))
            for page_index, page in enumerate(reader.pages, start=1):
                page_text = page.extract_text() or ""
                documents.append(
                    Document(
                        page_content=page_text,
                        metadata={
                            "source": filename,
                            "page_number": page_index,
                        },
                    )
                )
        else:
            text = content.decode("utf-8", errors="ignore")
            documents.append(
                Document(
                    page_content=text,
                    metadata={
                        "source": filename,
                        "page_number": None,
                    },
                )
            )

    chunked_docs: list[Document] = []
    if documents:
        chunked_docs = splitter.split_documents(documents)
        for chunk_id, doc in enumerate(chunked_docs):
            doc.metadata["chunk_id"] = chunk_id
        vector_store = get_vector_store(persist_directory=persist_directory)
        vector_store.add_documents(chunked_docs)
        if hasattr(vector_store, "persist"):
            vector_store.persist()

    return {"files": len(file_payloads), "chunks": len(chunked_docs)}


def reset_vector_store(persist_directory: str | None = None) -> dict:
    """Remove all previously ingested documents from the vector store.

    Important: On Windows, deleting the persistence directory can fail if SQLite
    files are open/locked. Prefer resetting the collection in-place.
    """
    directory = persist_directory or settings.chroma_dir
    vector_store = get_vector_store(persist_directory=directory)
    vector_store.reset_collection()
    if hasattr(vector_store, "persist"):
        vector_store.persist()
    return {
        "status": "reset",
        "chroma_dir": directory,
        "collection_name": "rag_docs",
    }
