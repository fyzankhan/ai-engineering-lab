from uuid import UUID
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload
from app.modules.naive_rag.indexing.fingerprint import content_fingerprint
from app.modules.naive_rag.indexing.schema import (
    IndexingCapabilities,
    IndexingConfiguration,
    IndexingStatusResponse,
)
from app.modules.naive_rag.posts.model import Post
from app.shared.chunking.config import ChunkingConfig
from app.shared.chunking.schema import ChunkingResponse
from app.shared.chunking.service import chunk_text
from app.integrations.embeddings.schema import EmbeddingInput, EmbeddingResponse
from app.integrations.embeddings.service import embed_items


def get_indexing_status(db: Session, post_id: UUID) -> IndexingStatusResponse:
    post = db.scalar(
        select(Post).options(joinedload(Post.category)).where(Post.id == post_id)
    )
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Post not found"
        )
    return IndexingStatusResponse(
        post_id=post.id,
        publication_status=post.status,
        indexing_status=post.indexing_status,
        indexed_at=post.indexed_at,
        indexed_chunk_count=post.indexed_chunk_count,
        indexed_content_hash=post.indexed_content_hash,
        current_content_hash=content_fingerprint(post),
        indexing_error=post.indexing_error,
        configuration=IndexingConfiguration(),
        capabilities=IndexingCapabilities(view_chunks=True, preview_embeddings=True),
    )


def preview_post_chunks(
    db: Session, post_id: UUID, chunk_size: int = 500, chunk_overlap: int = 100
) -> ChunkingResponse:
    post = db.scalar(
        select(Post).options(joinedload(Post.category)).where(Post.id == post_id)
    )
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Post not found"
        )
    config = ChunkingConfig(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    metadata = {
        "post_id": str(post.id),
        "post_title": post.title,
        "post_slug": post.slug,
        "category_id": str(post.category_id),
        "category_name": post.category.name if post.category else None,
        "published_at": post.published_at.isoformat() if post.published_at else None,
        "chunking_strategy": config.strategy,
        "chunk_size": config.chunk_size,
        "chunk_overlap": config.chunk_overlap,
        "content_hash": content_fingerprint(post),
    }
    return chunk_text(
        post.content, config=config, document_id=str(post.id), metadata=metadata
    )


def preview_post_embeddings(db: Session, post_id: UUID, chunk_size: int = 500, chunk_overlap: int = 100) -> EmbeddingResponse:
    result = preview_post_chunks(db, post_id, chunk_size, chunk_overlap)
    items = [EmbeddingInput(text=chunk.content, source_id=chunk.document_id, chunk_id=chunk.chunk_id, metadata=chunk.metadata) for chunk in result.chunks]
    return embed_items(items)
