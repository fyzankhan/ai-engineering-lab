from app.shared.chunking.config import ChunkingConfig
from app.shared.chunking.service import chunk_text, normalize_text
from tests.test_api import create_category, create_post, request


def test_recursive_chunking_defaults_and_order():
    result = chunk_text("Paragraph one.\n\nParagraph two. " * 30)
    assert result.configuration.chunk_size == 500
    assert result.configuration.chunk_overlap == 100
    assert [chunk.chunk_index for chunk in result.chunks] == list(range(len(result.chunks)))
    assert all(len(chunk.chunk_id) == 64 for chunk in result.chunks)


def test_chunking_custom_size_and_actual_overlap():
    result = chunk_text("word " * 300, ChunkingConfig(chunk_size=100, chunk_overlap=20))
    assert result.configuration.chunk_size == 100
    assert result.statistics.total_chunks > 1
    assert result.statistics.actual_overlaps


def test_chunking_normalizes_unicode_and_line_endings():
    assert normalize_text(" Café\r\n\r\n\r\nRésumé ") == "Café\n\nRésumé"


def test_chunking_rejects_invalid_overlap():
    try:
        ChunkingConfig(chunk_size=100, chunk_overlap=100)
    except ValueError as exc:
        assert "smaller" in str(exc)
    else:
        raise AssertionError("Expected invalid overlap to fail")


def test_global_chunking_endpoint(client):
    response = request(client, "POST", "/api/v1/chunking/split", json={"text": "A short document", "chunk_size": 10, "chunk_overlap": 2})
    assert response.status_code == 200
    assert response.json()["statistics"]["total_chunks"] >= 1


def test_post_chunk_preview_preserves_indexing_metadata(client):
    category = create_category(client)
    post = create_post(client, category["id"], title="Chunk Preview")
    response = request(client, "GET", f"/api/v1/naive-rag/posts/{post['id']}/chunks?chunk_size=10&chunk_overlap=2")
    assert response.status_code == 200
    status = request(client, "GET", f"/api/v1/naive-rag/posts/{post['id']}/indexing")
    assert status.json()["indexing_status"] == "not_indexed"
    assert status.json()["indexed_chunk_count"] == 0
