from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import Uuid

from app.core.database import Base


class Post(Base):
    __tablename__ = "naive_rag_posts"
    __table_args__ = (CheckConstraint("status IN ('draft', 'published')", name="ck_naive_rag_posts_status"), CheckConstraint("indexing_status IN ('not_indexed', 'indexing', 'indexed', 'outdated', 'failed')", name="ck_naive_rag_posts_indexing_status"), CheckConstraint("indexed_chunk_count >= 0", name="ck_naive_rag_posts_indexed_chunk_count"), Index("ix_naive_rag_posts_category_status", "category_id", "status"), Index("ix_naive_rag_posts_created_at", "created_at"), Index("ix_naive_rag_posts_indexing_status", "indexing_status"))

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    category_id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("naive_rag_categories.id", ondelete="RESTRICT"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    slug: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    excerpt: Mapped[str | None] = mapped_column(Text, nullable=True)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="draft", server_default="draft", index=True)
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now())
    indexing_status: Mapped[str] = mapped_column(String(20), nullable=False, default="not_indexed", server_default="not_indexed")
    indexed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    indexed_chunk_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")
    indexed_content_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)
    indexing_error: Mapped[str | None] = mapped_column(Text, nullable=True)

    category = relationship("Category", back_populates="posts")

