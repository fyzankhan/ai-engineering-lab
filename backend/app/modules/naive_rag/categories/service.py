import re
import unicodedata
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modules.naive_rag.categories.model import Category
from app.modules.naive_rag.categories.schema import CategoryCreate, CategoryUpdate
from app.modules.naive_rag.posts.model import Post


def make_slug(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode().lower()
    slug = re.sub(r"[^a-z0-9]+", "-", normalized).strip("-")
    return slug or "item"


def unique_slug(db: Session, value: str, max_length: int, current_id: UUID | None = None) -> str:
    base = make_slug(value)[:max_length].strip("-") or "item"
    candidate = base
    suffix = 2
    while True:
        query = select(Category.id).where(Category.slug == candidate)
        if current_id:
            query = query.where(Category.id != current_id)
        if db.scalar(query) is None:
            return candidate
        suffix_text = f"-{suffix}"
        candidate = f"{base[: max_length - len(suffix_text)].rstrip('-')}{suffix_text}"
        suffix += 1


def get_category_or_404(db: Session, category_id: UUID) -> Category:
    category = db.get(Category, category_id)
    if not category:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
    return category


def create_category(db: Session, data: CategoryCreate) -> Category:
    category = Category(name=data.name, description=data.description, slug=unique_slug(db, data.name, 100))
    db.add(category)
    try:
        db.commit()
        db.refresh(category)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Category name or slug already exists") from None
    return category


def list_categories(db: Session, page: int, page_size: int, search: str | None):
    query = select(Category)
    count_query = select(func.count()).select_from(Category)
    if search:
        pattern = f"%{search.strip()}%"
        condition = or_(Category.name.ilike(pattern), Category.description.ilike(pattern))
        query = query.where(condition)
        count_query = count_query.where(condition)
    total = db.scalar(count_query) or 0
    items = db.scalars(query.order_by(Category.created_at.desc()).offset((page - 1) * page_size).limit(page_size)).all()
    return items, total


def update_category(db: Session, category_id: UUID, data: CategoryUpdate) -> Category:
    category = get_category_or_404(db, category_id)
    changes = data.model_dump(exclude_unset=True)
    if "name" in changes and changes["name"] != category.name:
        category.name = changes["name"]
        category.slug = unique_slug(db, category.name, 100, category.id)
    if "description" in changes:
        category.description = changes["description"]
    try:
        db.commit()
        db.refresh(category)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Category name or slug already exists") from None
    return category


def delete_category(db: Session, category_id: UUID) -> None:
    category = get_category_or_404(db, category_id)
    if db.scalar(select(Post.id).where(Post.category_id == category.id).limit(1)):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Cannot delete a category containing posts")
    db.delete(category)
    db.commit()

