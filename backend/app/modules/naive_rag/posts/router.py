from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.naive_rag.indexing.enums import IndexingStatus
from app.modules.naive_rag.posts.schema import PostCreate, PostListResponse, PostResponse, PostUpdate
from app.modules.naive_rag.posts.service import create_post, delete_post, get_post_or_404, list_posts, publish_post, unpublish_post, update_post

router = APIRouter(prefix="/posts", tags=["naive-rag-posts"])


@router.get("", response_model=PostListResponse)
def get_posts(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), category_id: UUID | None = None, post_status: Literal["draft", "published"] | None = Query(default=None, alias="status"), indexing_status: IndexingStatus | None = None, search: str | None = None, db: Session = Depends(get_db)):
    items, total = list_posts(db, page, page_size, category_id, post_status, search, indexing_status)
    return {"items": items, "total": total, "page": page, "page_size": page_size}


@router.post("", response_model=PostResponse, status_code=status.HTTP_201_CREATED)
def post_post(data: PostCreate, db: Session = Depends(get_db)):
    return create_post(db, data)


@router.get("/{post_id}", response_model=PostResponse)
def get_post(post_id: UUID, db: Session = Depends(get_db)):
    return get_post_or_404(db, post_id)


@router.patch("/{post_id}", response_model=PostResponse)
def patch_post(post_id: UUID, data: PostUpdate, db: Session = Depends(get_db)):
    return update_post(db, post_id, data)


@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_post(post_id: UUID, db: Session = Depends(get_db)):
    delete_post(db, post_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{post_id}/publish", response_model=PostResponse)
def publish(post_id: UUID, db: Session = Depends(get_db)):
    return publish_post(db, post_id)


@router.post("/{post_id}/unpublish", response_model=PostResponse)
def unpublish(post_id: UUID, db: Session = Depends(get_db)):
    return unpublish_post(db, post_id)

