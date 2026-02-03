from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    question: str
    top_k: int = 4


class Citation(BaseModel):
    source: str
    page_number: int | None = None
    chunk_id: str
    quote: str


class QueryResponse(BaseModel):
    answer: str
    citations: list[Citation] = Field(default_factory=list)
    confidence: float
