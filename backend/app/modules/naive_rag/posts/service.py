from datetime import datetime, timezone
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from app.modules.naive_rag.categories.model import Category
from app.modules.naive_rag.categories.service import make_slug
from app.modules.naive_rag.posts.model import Post
from app.modules.naive_rag.posts.schema import PostCreate, PostUpdate
from app.modules.naive_rag.indexing.enums import IndexingStatus


def unique_post_slug(db: Session, value: str, current_id: UUID | None = None) -> str:
    base = make_slug(value)[:255].strip("-") or "post"
    candidate = base
    suffix = 2
    while True:
        query = select(Post.id).where(Post.slug == candidate)
        if current_id:
            query = query.where(Post.id != current_id)
        if db.scalar(query) is None:
            return candidate
        suffix_text = f"-{suffix}"
        candidate = f"{base[: 255 - len(suffix_text)].rstrip('-')}{suffix_text}"
        suffix += 1


def get_post_or_404(db: Session, post_id: UUID) -> Post:
    post = db.scalar(select(Post).options(joinedload(Post.category)).where(Post.id == post_id))
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    return post


def require_category(db: Session, category_id: UUID) -> Category:
    category = db.get(Category, category_id)
    if not category:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
    return category


def create_post(db: Session, data: PostCreate) -> Post:
    require_category(db, data.category_id)
    post = Post(category_id=data.category_id, title=data.title, slug=unique_post_slug(db, data.title), excerpt=data.excerpt, content=data.content)
    db.add(post)
    try:
        db.commit()
        return get_post_or_404(db, post.id)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Post slug already exists") from None


def list_posts(db: Session, page: int, page_size: int, category_id: UUID | None, post_status: str | None, search: str | None, indexing_status: IndexingStatus | None = None):
    query = select(Post).options(joinedload(Post.category))
    count_query = select(func.count()).select_from(Post)
    conditions = []
    if category_id:
        conditions.append(Post.category_id == category_id)
    if post_status:
        conditions.append(Post.status == post_status)
    if indexing_status:
        conditions.append(Post.indexing_status == indexing_status.value)
    if search:
        pattern = f"%{search.strip()}%"
        conditions.append(or_(Post.title.ilike(pattern), Post.excerpt.ilike(pattern), Post.content.ilike(pattern)))
    if conditions:
        query = query.where(*conditions)
        count_query = count_query.where(*conditions)
    total = db.scalar(count_query) or 0
    items = db.scalars(query.order_by(Post.created_at.desc()).offset((page - 1) * page_size).limit(page_size)).unique().all()
    return items, total


def update_post(db: Session, post_id: UUID, data: PostUpdate) -> Post:
    post = get_post_or_404(db, post_id)
    changes = data.model_dump(exclude_unset=True)
    if "category_id" in changes:
        require_category(db, changes["category_id"])
        post.category_id = changes["category_id"]
    if "title" in changes:
        post.title = changes["title"]
        post.slug = unique_post_slug(db, post.title, post.id)
    if "excerpt" in changes:
        post.excerpt = changes["excerpt"]
    if "content" in changes:
        post.content = changes["content"]
    try:
        db.commit()
        return get_post_or_404(db, post.id)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Post slug already exists") from None


def delete_post(db: Session, post_id: UUID) -> None:
    post = get_post_or_404(db, post_id)
    db.delete(post)
    db.commit()


def publish_post(db: Session, post_id: UUID) -> Post:
    post = get_post_or_404(db, post_id)
    require_category(db, post.category_id)
    if not post.content.strip():
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Post content must not be empty")
    if post.status == "published":
        return post
    post.status = "published"
    post.published_at = datetime.now(timezone.utc)
    db.commit()
    return get_post_or_404(db, post.id)


def unpublish_post(db: Session, post_id: UUID) -> Post:
    post = get_post_or_404(db, post_id)
    if post.status == "draft" and post.published_at is None:
        return post
    post.status = "draft"
    post.published_at = None
    db.commit()
    return get_post_or_404(db, post.id)


def list_public_posts(db: Session, page: int, page_size: int, category_id: UUID | None, search: str | None):
    conditions = [Post.status == "published"]
    if category_id:
        conditions.append(Post.category_id == category_id)
    if search:
        conditions.append(Post.title.ilike(f"%{search.strip()}%"))
    query = select(Post).options(joinedload(Post.category)).where(*conditions)
    count_query = select(func.count()).select_from(Post).where(*conditions)
    total = db.scalar(count_query) or 0
    items = db.scalars(query.order_by(Post.published_at.desc().nullslast(), Post.created_at.desc()).offset((page - 1) * page_size).limit(page_size)).unique().all()
    return items, total


def get_public_post_by_slug(db: Session, slug: str) -> Post:
    post = db.scalar(select(Post).options(joinedload(Post.category)).where(Post.slug == slug, Post.status == "published"))
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Published post not found")
    return post


def list_public_categories(db: Session, page: int, page_size: int, search: str | None):
    query = select(Category).where(Category.posts.any(Post.status == "published"))
    count_query = select(func.count()).select_from(Category).where(Category.posts.any(Post.status == "published"))
    if search:
        pattern = f"%{search.strip()}%"
        condition = or_(Category.name.ilike(pattern), Category.description.ilike(pattern))
        query = query.where(condition)
        count_query = count_query.where(condition)
    total = db.scalar(count_query) or 0
    items = db.scalars(query.order_by(Category.name.asc()).offset((page - 1) * page_size).limit(page_size)).all()
    return items, total

