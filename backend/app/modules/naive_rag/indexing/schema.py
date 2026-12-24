from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, ConfigDict
from app.modules.naive_rag.indexing.enums import IndexingStatus


class IndexingConfiguration(BaseModel):
    vector_store: str = "qdrant"
    collection_name: str = "naive_rag_posts"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    embedding_dimensions: int = 384
    distance_metric: str = "cosine"


class IndexingCapabilities(BaseModel):
    index: bool = False
    reindex: bool = False
    remove_vectors: bool = False
    view_chunks: bool = False
    view_vectors: bool = False
    preview_embeddings: bool = False
    view_processed_content: bool = False


class IndexingStatusResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    post_id: UUID
    publication_status: str
    indexing_status: IndexingStatus
    indexed_at: datetime | None
    indexed_chunk_count: int
    indexed_content_hash: str | None
    current_content_hash: str
    indexing_error: str | None
    configuration: IndexingConfiguration
    capabilities: IndexingCapabilities
