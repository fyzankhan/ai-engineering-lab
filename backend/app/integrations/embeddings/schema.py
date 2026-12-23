from pydantic import BaseModel, ConfigDict, Field, field_validator


class EmbeddingInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    text: str = Field(min_length=1, max_length=100_000)
    source_id: str | None = None
    chunk_id: str | None = None
    metadata: dict[str, object] = Field(default_factory=dict)

    @field_validator("text")
    @classmethod
    def non_empty(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("text must not be empty")
        return value


class EmbedRequest(EmbeddingInput):
    pass


class EmbedBatchRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    items: list[EmbeddingInput] = Field(min_length=1, max_length=256)


class SimilarityRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    text_a: str | None = Field(default=None, max_length=100_000)
    text_b: str | None = Field(default=None, max_length=100_000)
    texts: list[str] | None = Field(default=None, min_length=2, max_length=8)
    vector_a: list[float] | None = None
    vector_b: list[float] | None = None


class EmbeddingConfiguration(BaseModel):
    model_name: str
    device: str
    dimensions: int
    batch_size: int
    normalize_embeddings: bool
    max_sequence_length: int | None
    cache_dir: str


class EmbeddingStatusResponse(BaseModel):
    configured: bool
    state: str
    model_loaded: bool
    initialization_error: str | None
    configuration: EmbeddingConfiguration


class EmbeddingItem(BaseModel):
    embedding_id: str
    source_id: str | None
    chunk_id: str | None
    content: str
    model_name: str
    dimensions: int
    vector: list[float]
    character_count: int
    token_count: int | None
    truncated: bool
    vector_norm: float
    metadata: dict[str, object]


class EmbeddingStatistics(BaseModel):
    embedding_count: int
    dimensions: int
    batch_size: int
    total_duration_ms: float
    model_initialization_ms: float
    average_duration_ms: float
    embeddings_per_second: float
    minimum_value: float
    maximum_value: float
    mean_value: float
    average_vector_norm: float
    truncated_input_count: int


class EmbeddingResponse(BaseModel):
    configuration: EmbeddingConfiguration
    embeddings: list[EmbeddingItem]
    statistics: EmbeddingStatistics


class SimilarityResponse(BaseModel):
    score: float | None
    scores: list[list[float]] | None
    dimensions: int
    latency_ms: float
    metric: str = "cosine similarity"
