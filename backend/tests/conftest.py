import os

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import get_db
from app.core.database import Base
from app.main import app
from app.modules.naive_rag.categories.model import Category
from app.modules.naive_rag.posts.model import Post


@pytest.fixture
def client():
    test_database_url = os.getenv("TEST_DATABASE_URL", "sqlite+pysqlite:///:memory:")
    engine_options = {}
    if test_database_url.startswith("sqlite"):
        engine_options = {"connect_args": {"check_same_thread": False}, "poolclass": StaticPool}
    engine = create_engine(test_database_url, **engine_options)
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    def override_get_db():
        db = session_factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    yield app
    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)
    engine.dispose()

