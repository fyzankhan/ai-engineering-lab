import json
from pathlib import Path
from urllib.error import URLError

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.core.database import Base
from app.modules.naive_rag.categories.model import Category
from app.modules.naive_rag.posts.model import Post
from scripts.fetch_oscar_movies import Collector, category_for_genres, normalize_movie, slugify
from scripts.generate_movie_posts import render_post
from scripts.seed_oscar_movies import seed_movies


def test_normalize_movie_deduplicates_derived_cast_and_preserves_awards():
    movie = {"id": 7, "title": "Example Film", "release_date": "2001-01-01", "genres": ["Drama"], "runtime": 120, "origin_country": ["US"], "nominations": [{"id": 1, "winner": True, "nominee": "A Director", "category": "Directing", "ceremony_year": 2002}, {"id": 2, "winner": True, "nominee": "A Star", "category": "Actor In A Leading Role", "ceremony_year": 2002}, {"id": 3, "winner": False, "nominee": "A Star", "category": "Actor In A Leading Role", "ceremony_year": 2002}]}
    normalized = normalize_movie(movie, source_url="https://example.test/movie/7", retrieved_at="2026-01-01T00:00:00+00:00")
    assert normalized["release_year"] == 2001
    assert normalized["director"] == "A Director"
    assert normalized["cast"] == ["A Star"]
    assert normalized["academy_award_wins"] == 2
    assert normalized["primary_category"] == "Drama"


def test_category_assignment_and_unique_slug():
    assert category_for_genres(["Science Fiction", "Drama"]) == "Drama"
    assert category_for_genres(["Unknown Genre"]) == "Other"
    assert slugify("The Lord of the Rings: The Return") == "the-lord-of-the-rings-the-return"


def test_markdown_generation_omits_unavailable_sections():
    content = render_post({"title": "Known Film", "release_year": 2000, "primary_category": "Drama", "external_movie_id": "1", "description": None, "director": None, "cast": [], "country": [], "language": [], "runtime_minutes": None, "genres": [], "award_categories": [], "sources": {"oscarbase": "https://example.test"}}, "oscar-known-film-2000")
    assert "# Known Film (2000)" in content
    assert "## Movie Description" not in content
    assert "https://example.test" in content


def test_collector_retries_and_raises_api_failure(tmp_path, monkeypatch):
    collector = Collector(tmp_path / "cache", retries=1)
    def fail(*_args, **_kwargs):
        raise URLError("offline")
    monkeypatch.setattr("scripts.fetch_oscar_movies.urlopen", fail)
    with pytest.raises(RuntimeError):
        collector.get_json("https://example.test/failure")


def test_seed_is_dry_run_safe_and_idempotent(tmp_path):
    engine = create_engine("sqlite+pysqlite:///:memory:")
    Base.metadata.create_all(engine)
    posts_dir = tmp_path / "posts"
    posts_dir.mkdir()
    (posts_dir / "oscar-example-2000.md").write_text("# Example", encoding="utf-8")
    movies = [{"title": "Example", "post_slug": "oscar-example-2000", "primary_category": "Drama"}]
    categories = [{"name": "Drama", "slug": "drama"}]
    with Session(engine) as db:
        assert seed_movies(db, movies, categories, posts_dir, dry_run=True)["inserted"] == 1
        assert db.scalar(select(Post.id)) is None
        assert seed_movies(db, movies, categories, posts_dir)["inserted"] == 1
        assert seed_movies(db, movies, categories, posts_dir)["updated"] == 1
        post = db.scalar(select(Post))
        assert post.status == "published"
        assert post.category.name == "Drama"
    engine.dispose()

