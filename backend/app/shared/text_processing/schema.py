from pydantic import BaseModel, ConfigDict, Field, field_validator


class TextProcessingRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    raw_content: str = Field(min_length=1, max_length=1_000_000)
    document_id: str | None = Field(default=None, max_length=255)
    source_type: str = Field(default="markdown", min_length=1, max_length=100)
    source_id: str | None = Field(default=None, max_length=255)
    title: str | None = Field(default=None, max_length=255)
    metadata: dict[str, object] = Field(default_factory=dict)

    @field_validator("raw_content")
    @classmethod
    def validate_raw_content(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("raw_content must not be empty")
        return value

    @field_validator("source_type")
    @classmethod
    def validate_source_type(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("source_type must not be empty")
        return value


class TextProcessingStatistics(BaseModel):
    model_config = ConfigDict(extra="forbid")

    original_character_count: int
    normalized_character_count: int
    original_word_count: int
    normalized_word_count: int
    paragraph_count: int
    heading_count: int
    character_reduction_percentage: float
    processing_duration_ms: float


class ProcessedDocument(BaseModel):
    model_config = ConfigDict(extra="forbid")

    document_id: str
    source_type: str
    source_id: str | None
    title: str | None
    raw_content: str
    normalized_content: str
    metadata: dict[str, object]
    statistics: TextProcessingStatistics
    processing_version: str
    processing_duration_ms: float
