from uuid import UUID
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.modules.naive_rag.indexing.schema import IndexingStatusResponse
from app.modules.naive_rag.indexing.service import get_indexing_status, get_processed_post_content, preview_post_chunks, preview_post_embeddings
from app.integrations.embeddings.schema import EmbeddingResponse
from app.shared.chunking.schema import ChunkingResponse
from app.shared.text_processing.schema import ProcessedDocument
from fastapi import Query

router = APIRouter(prefix="/posts", tags=["naive-rag-indexing"])


@router.get("/{post_id}/indexing", response_model=IndexingStatusResponse)
def indexing_status(post_id: UUID, db: Session = Depends(get_db)):
    return get_indexing_status(db, post_id)


@router.get("/{post_id}/chunks", response_model=ChunkingResponse)
def post_chunks(post_id: UUID, chunk_size: int = Query(500, ge=1, le=100_000), chunk_overlap: int = Query(100, ge=0, le=99_999), db: Session = Depends(get_db)):
    return preview_post_chunks(db, post_id, chunk_size, chunk_overlap)


@router.get("/{post_id}/embeddings", response_model=EmbeddingResponse)
def post_embeddings(post_id: UUID, chunk_size: int = Query(500, ge=1, le=100_000), chunk_overlap: int = Query(100, ge=0, le=99_999), db: Session = Depends(get_db)):
    return preview_post_embeddings(db, post_id, chunk_size, chunk_overlap)


@router.get("/{post_id}/processed-content", response_model=ProcessedDocument)
def processed_post_content(post_id: UUID, db: Session = Depends(get_db)):
    return get_processed_post_content(db, post_id)
