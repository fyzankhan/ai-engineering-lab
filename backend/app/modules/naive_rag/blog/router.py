from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.naive_rag.categories.schema import CategoryListResponse
from app.modules.naive_rag.posts.schema import (
    PublicPostListResponse,
    PublicPostResponse,
)
from app.modules.naive_rag.posts.service import (
    get_public_post_by_slug,
    list_public_categories,
    list_public_posts,
)

router = APIRouter(prefix="/blog", tags=["naive-rag-blog"])


@router.get("/posts", response_model=PublicPostListResponse)
def get_public_posts(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    category_id: UUID | None = None,
    search: str | None = None,
    db: Session = Depends(get_db),
):
    items, total = list_public_posts(db, page, page_size, category_id, search)
    return {"items": items, "total": total, "page": page, "page_size": page_size}


@router.get("/posts/{slug}", response_model=PublicPostResponse)
def get_public_post(slug: str, db: Session = Depends(get_db)):
    return get_public_post_by_slug(db, slug)


@router.get("/categories", response_model=CategoryListResponse)
def get_public_categories(
    page: int = Query(1, ge=1),
    page_size: int = Query(100, ge=1, le=100),
    search: str | None = None,
    db: Session = Depends(get_db),
):
    items, total = list_public_categories(db, page, page_size, search)
    return {"items": items, "total": total, "page": page, "page_size": page_size}
