"""Idempotently seed generated Oscar movie posts into the existing blog tables."""

from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.modules.naive_rag.categories.model import Category
from app.modules.naive_rag.posts.model import Post
from scripts.fetch_oscar_movies import DEFAULT_ROOT


def load_dataset(root: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    movies = json.loads((root / "movies.json").read_text(encoding="utf-8"))
    categories = json.loads((root / "categories.json").read_text(encoding="utf-8"))
    return movies, categories


def seed_movies(db: Session, movies: list[dict[str, Any]], categories: list[dict[str, Any]], posts_dir: Path, dry_run: bool = False) -> dict[str, int]:
    stats = {"inserted": 0, "updated": 0, "skipped": 0, "failed": 0}
    category_map: dict[str, Category] = {}
    for item in categories:
        category = db.scalar(select(Category).where(Category.name == item["name"]))
        if not category:
            category = Category(name=item["name"], slug=item["slug"], description="Oscar movie dataset category")
            if not dry_run:
                db.add(category)
                db.flush()
        category_map[item["name"]] = category
    if not dry_run:
        db.commit()
    else:
        db.rollback()
        category_map = {item["name"]: db.scalar(select(Category).where(Category.name == item["name"])) for item in categories}
    for movie in movies:
        slug = movie.get("post_slug")
        if not slug:
            stats["failed"] += 1
            continue
        category_name = movie.get("primary_category") or "Other"
        category = category_map.get(category_name)
        if not category and not dry_run:
            stats["failed"] += 1
            continue
        existing = db.scalar(select(Post).where(Post.slug == slug))
        if existing:
            if slug.startswith("oscar-") and not dry_run:
                content_path = posts_dir / f"{slug}.md"
                if content_path.exists():
                    existing.category_id = category.id
                    existing.title = movie["title"]
                    existing.content = content_path.read_text(encoding="utf-8")
                    existing.status = "published"
                    existing.published_at = existing.published_at or datetime.now(UTC)
                    db.commit()
                    stats["updated"] += 1
                else:
                    stats["skipped"] += 1
            else:
                stats["skipped"] += 1
            continue
        content_path = posts_dir / f"{slug}.md"
        if not content_path.exists():
            stats["failed"] += 1
            continue
        if dry_run:
            stats["inserted"] += 1
            continue
        try:
            post = Post(category_id=category.id, title=movie["title"], slug=slug, excerpt=f"Facts and Academy Award history for {movie['title']}", content=content_path.read_text(encoding="utf-8"), status="published", published_at=datetime.now(UTC))
            db.add(post)
            db.commit()
            stats["inserted"] += 1
        except IntegrityError:
            db.rollback()
            stats["failed"] += 1
    return stats


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--dataset-dir", type=Path, default=DEFAULT_ROOT)
    args = parser.parse_args()
    movies, categories = load_dataset(args.dataset_dir)
    with SessionLocal() as db:
        stats = seed_movies(db, movies, categories, args.dataset_dir / "posts", dry_run=args.dry_run)
    mode = "dry run" if args.dry_run else "seed"
    print(f"Oscar dataset {mode}: inserted={stats['inserted']} updated={stats['updated']} skipped={stats['skipped']} failed={stats['failed']}")


if __name__ == "__main__":
    main()
