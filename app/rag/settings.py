from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class AppSettings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[2] / ".env",
        env_file_encoding="utf-8",
    )

    app_name: str = "RAG Docs Assistant"
    chroma_dir: str = "chroma_db"
    chunk_size: int = 1000
    chunk_overlap: int = 200
    min_score: float = 0.2
    openai_api_key: str | None = None
    openai_model: str = "gpt-4o-mini"
    openai_embeddings_model: str = "text-embedding-3-small"


settings = AppSettings()
