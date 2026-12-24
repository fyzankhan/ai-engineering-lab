from uuid import uuid4

from app.modules.naive_rag.indexing.enums import IndexingStatus
from app.modules.naive_rag.indexing.fingerprint import content_fingerprint
from app.modules.naive_rag.indexing.lifecycle import can_transition
from tests.test_api import create_category, create_post, request


def test_indexing_status_endpoint_is_read_only_and_disabled(client):
    category = create_category(client)
    post = create_post(client, category["id"])
    response = request(client, "GET", f"/api/v1/naive-rag/posts/{post['id']}/indexing")
    assert response.status_code == 200
    body = response.json()
    assert body["indexing_status"] == "not_indexed"
    assert body["indexed_chunk_count"] == 0
    assert len(body["current_content_hash"]) == 64
    assert body["capabilities"] == {"index": False, "reindex": False, "remove_vectors": False, "view_chunks": True, "view_vectors": False, "preview_embeddings": True, "view_processed_content": True}


def test_indexing_status_endpoint_handles_missing_post(client):
    assert request(client, "GET", f"/api/v1/naive-rag/posts/{uuid4()}/indexing").status_code == 404


def test_indexing_lifecycle_transitions():
    assert can_transition(IndexingStatus.NOT_INDEXED, IndexingStatus.INDEXING)
    assert can_transition(IndexingStatus.INDEXING, IndexingStatus.INDEXED)
    assert can_transition(IndexingStatus.INDEXING, IndexingStatus.FAILED)
    assert not can_transition(IndexingStatus.NOT_INDEXED, IndexingStatus.INDEXED)


def test_content_fingerprint_changes_with_source_content():
    class Category:
        name = "Engineering"

    class Post:
        title = "Title"
        slug = "title"
        excerpt = None
        content = "Body"
        category_id = uuid4()
        category = Category()

    post = Post()
    first = content_fingerprint(post)
    post.content = "Updated body"
    assert first != content_fingerprint(post)
