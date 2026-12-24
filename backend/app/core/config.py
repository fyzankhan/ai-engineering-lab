from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "RAG Engineering Lab"
    app_version: str = "0.1.0"
    app_env: str = "development"
    database_url: str = "postgresql+psycopg://rag_lab:rag_lab_dev@localhost:5432/rag_engineering_lab"
    frontend_origin: str = "http://localhost:3000"
    groq_api_key: str | None = None
    groq_model: str = "llama-3.1-8b-instant"
    groq_temperature: float = 0.0
    groq_max_tokens: int = 512
    groq_timeout: int = 30
    groq_max_retries: int = 1
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    embedding_device: str = "cpu"
    embedding_batch_size: int = 32
    embedding_normalize: bool = True
    embedding_cache_dir: str = ".cache/embeddings"
    text_processing_version: str = "text-processing-v1"
    text_processing_max_input_characters: int = 1_000_000

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()

