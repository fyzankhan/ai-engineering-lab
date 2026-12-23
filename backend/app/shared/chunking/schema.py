from pydantic import BaseModel, ConfigDict, Field, field_validator


class ChunkingRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    text: str = Field(min_length=1, max_length=1_000_000)
    strategy: str = "recursive_character"
    chunk_size: int = Field(default=500, ge=1, le=100_000)
    chunk_overlap: int = Field(default=100, ge=0, le=99_999)

    @field_validator("text")
    @classmethod
    def non_empty_text(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("text must not be empty")
        return value


class ChunkingConfigurationResponse(BaseModel):
    strategy: str
    chunk_size: int
    chunk_overlap: int
    length_function: str = "len"
    measurement_unit: str = "characters"
    separators: list[str]
    keep_separator: bool
    add_start_index: bool
    strip_whitespace: bool


class ChunkResponse(BaseModel):
    chunk_id: str
    document_id: str
    chunk_index: int
    content: str
    character_count: int
    word_count: int
    start_index: int | None
    end_index: int | None
    actual_overlap: int | None
    metadata: dict[str, object]


class ChunkingStatistics(BaseModel):
    original_character_count: int
    original_word_count: int
    total_chunks: int
    minimum_chunk_size: int
    maximum_chunk_size: int
    average_chunk_size: float
    total_chunk_characters: int
    configured_overlap: int
    actual_overlaps: list[int]
    average_actual_overlap: float | None
    latency_ms: float


class ChunkingResponse(BaseModel):
    configuration: ChunkingConfigurationResponse
    normalized_text: str
    chunks: list[ChunkResponse]
    statistics: ChunkingStatistics
