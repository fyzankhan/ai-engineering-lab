from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator
from app.modules.naive_rag.indexing.enums import IndexingStatus


def non_empty(value: str) -> str:
    value = value.strip()
    if not value:
        raise ValueError("must not be empty")
    return value


class PostCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    category_id: UUID
    title: str = Field(min_length=1, max_length=255)
    excerpt: str | None = None
    content: str = Field(min_length=1)

    @field_validator("title", "content")
    @classmethod
    def validate_text(cls, value: str) -> str:
        return non_empty(value)


class PostUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    category_id: UUID | None = None
    title: str | None = Field(default=None, min_length=1, max_length=255)
    excerpt: str | None = None
    content: str | None = Field(default=None, min_length=1)

    @field_validator("title", "content")
    @classmethod
    def validate_text(cls, value: str | None) -> str | None:
        return non_empty(value) if value is not None else None


class CategorySummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    slug: str


class PostResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    category_id: UUID
    title: str
    slug: str
    excerpt: str | None
    content: str
    status: str
    published_at: datetime | None
    created_at: datetime
    updated_at: datetime
    indexing_status: IndexingStatus
    indexed_at: datetime | None
    indexed_chunk_count: int
    category: CategorySummary


class PublicPostResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    category_id: UUID
    title: str
    slug: str
    excerpt: str | None
    content: str
    status: str
    published_at: datetime | None
    created_at: datetime
    updated_at: datetime
    category: CategorySummary


class PostListResponse(BaseModel):
    items: list[PostResponse]
    total: int
    page: int
    page_size: int


class PublicPostListResponse(BaseModel):
    items: list[PublicPostResponse]
    total: int
    page: int
    page_size: int

