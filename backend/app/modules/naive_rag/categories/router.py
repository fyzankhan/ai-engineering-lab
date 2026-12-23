from uuid import UUID

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.naive_rag.categories.schema import CategoryCreate, CategoryListResponse, CategoryResponse, CategoryUpdate
from app.modules.naive_rag.categories.service import create_category, delete_category, get_category_or_404, list_categories, update_category

router = APIRouter(prefix="/categories", tags=["naive-rag-categories"])


@router.get("", response_model=CategoryListResponse)
def get_categories(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), search: str | None = None, db: Session = Depends(get_db)):
    items, total = list_categories(db, page, page_size, search)
    return {"items": items, "total": total, "page": page, "page_size": page_size}


@router.post("", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
def post_category(data: CategoryCreate, db: Session = Depends(get_db)):
    return create_category(db, data)


@router.get("/{category_id}", response_model=CategoryResponse)
def get_category(category_id: UUID, db: Session = Depends(get_db)):
    return get_category_or_404(db, category_id)


@router.patch("/{category_id}", response_model=CategoryResponse)
def patch_category(category_id: UUID, data: CategoryUpdate, db: Session = Depends(get_db)):
    return update_category(db, category_id, data)


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_category(category_id: UUID, db: Session = Depends(get_db)):
    delete_category(db, category_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)

