from pathlib import Path
from unittest.mock import patch

import pytest

from app.integrations.embeddings.schema import (
    EmbeddingConfiguration,
    EmbeddingResponse,
    EmbeddingStatistics,
)
from app.shared.chunking.config import ChunkingConfig
from app.shared.chunking.service import chunk_text
from app.shared.text_processing.config import TextProcessingConfig
from app.shared.text_processing.service import process_text
from tests.test_api import create_category, create_post, request


def test_markdown_processing_preserves_content_and_removes_markup():
    raw = """---
title: The Matrix
status: published
---

# The Matrix (1999)

**Director:** Lana Wachowski. [OscarBase](https://api.oscarbase.com/movie/6727)

<script>alert('remove me')</script>
<style>.decorative { color: red; }</style>

## Academy Awards

- Sound - ceremony 2000
- Best Picture nomination

| Category | Year |
| --- | --- |
| Visual Effects | 2000 |

Café\x00
"""

    document = process_text(raw, document_id="matrix", source_type="naive_rag_post")

    assert document.title == "The Matrix"
    assert "The Matrix (1999)" in document.normalized_content
    assert "Lana Wachowski" in document.normalized_content
    assert "Best Picture nomination" in document.normalized_content
    assert "Visual Effects | 2000" in document.normalized_content
    assert "https://api.oscarbase.com/movie/6727" in document.normalized_content
    assert "alert" not in document.normalized_content
    assert "decorative" not in document.normalized_content
    assert "**" not in document.normalized_content
    assert "# The Matrix" not in document.normalized_content
    assert "Café" in document.normalized_content
    assert document.statistics.heading_count == 2
    assert document.statistics.paragraph_count > 0
    assert document.metadata["frontmatter"]["status"] == "published"
    assert document.metadata["source_references"] == ["https://api.oscarbase.com/movie/6727"]


def test_processing_is_deterministic_and_tracks_statistics():
    raw = "# Title\r\n\r\nParagraph   with\tspacing."

    first = process_text(raw)
    second = process_text(raw)

    assert first.normalized_content == second.normalized_content
    assert first.document_id == second.document_id
    assert first.statistics.original_character_count == len(raw)
    assert first.statistics.normalized_character_count == len(first.normalized_content)
    assert first.statistics.processing_duration_ms >= 0
    assert first.processing_version == "text-processing-v1"


def test_processing_rejects_empty_and_configured_oversized_input():
    with pytest.raises(ValueError, match="must not be empty"):
        process_text("   ")

    with patch(
        "app.shared.text_processing.service.get_text_processing_config",
        return_value=TextProcessingConfig("test", 4),
    ):
        with pytest.raises(ValueError, match="character limit"):
            process_text("12345")


def test_global_text_processing_endpoint(client):
    response = request(
        client,
        "POST",
        "/api/v1/text-processing/normalize",
        json={"raw_content": "# Heading\n\n**Readable** text", "source_id": "demo"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["source_id"] == "demo"
    assert body["normalized_content"] == "Heading\n\nReadable text"
    assert body["statistics"]["heading_count"] == 1

    empty = request(client, "POST", "/api/v1/text-processing/normalize", json={"raw_content": " "})
    assert empty.status_code == 422


def test_post_processed_content_preserves_source_and_indexing_metadata(client):
    category = create_category(client)
    post = create_post(client, category["id"], title="The Matrix")
    updated = request(
        client,
        "PATCH",
        f"/api/v1/naive-rag/posts/{post['id']}",
        json={"content": "# The Matrix (1999)\n\n**Award:** Visual Effects"},
    )
    assert updated.status_code == 200
    before_status = request(client, "GET", f"/api/v1/naive-rag/posts/{post['id']}/indexing").json()

    processed = request(client, "GET", f"/api/v1/naive-rag/posts/{post['id']}/processed-content")

    assert processed.status_code == 200
    body = processed.json()
    assert body["title"] == "The Matrix"
    assert body["normalized_content"] == "The Matrix (1999)\n\nAward: Visual Effects"
    assert body["metadata"]["post_id"] == post["id"]
    assert body["metadata"]["publication_status"] == "draft"
    assert len(body["metadata"]["content_hash"]) == 64
    after_post = request(client, "GET", f"/api/v1/naive-rag/posts/{post['id']}").json()
    after_status = request(client, "GET", f"/api/v1/naive-rag/posts/{post['id']}/indexing").json()
    assert after_post["content"] == "# The Matrix (1999)\n\n**Award:** Visual Effects"
    assert after_status["indexing_status"] == before_status["indexing_status"]
    assert after_status["indexed_chunk_count"] == before_status["indexed_chunk_count"]

    missing = request(client, "GET", "/api/v1/naive-rag/posts/00000000-0000-0000-0000-000000000000/processed-content")
    assert missing.status_code == 404


def test_chunking_consumes_canonical_document_and_offsets():
    raw = "# Heading\n\n**Alpha** beta gamma delta epsilon"
    result = chunk_text(raw, ChunkingConfig(chunk_size=18, chunk_overlap=0), document_id="document")

    assert all("#" not in chunk.content and "**" not in chunk.content for chunk in result.chunks)
    assert all(chunk.metadata["processing_version"] == "text-processing-v1" for chunk in result.chunks)
    assert all(chunk.start_index is not None for chunk in result.chunks)
    for chunk in result.chunks:
        assert result.normalized_text[chunk.start_index : chunk.end_index] == chunk.content


def test_post_embedding_preview_receives_canonical_chunks(client):
    category = create_category(client)
    post = create_post(client, category["id"], title="Embedding Preview")
    request(
        client,
        "PATCH",
        f"/api/v1/naive-rag/posts/{post['id']}",
        json={"content": "# Heading\n\n**Readable** content"},
    )
    fake_response = EmbeddingResponse(
        configuration=EmbeddingConfiguration(
            model_name="test",
            device="cpu",
            dimensions=384,
            batch_size=32,
            normalize_embeddings=True,
            max_sequence_length=128,
            cache_dir=".cache",
        ),
        embeddings=[],
        statistics=EmbeddingStatistics(
            embedding_count=0,
            dimensions=384,
            batch_size=32,
            total_duration_ms=0,
            model_initialization_ms=0,
            average_duration_ms=0,
            embeddings_per_second=0,
            minimum_value=0,
            maximum_value=0,
            mean_value=0,
            average_vector_norm=0,
            truncated_input_count=0,
        ),
    )
    with patch("app.modules.naive_rag.indexing.service.embed_items", return_value=fake_response) as embed:
        response = request(client, "GET", f"/api/v1/naive-rag/posts/{post['id']}/embeddings")

    assert response.status_code == 200
    texts = [item.text for item in embed.call_args.args[0]]
    assert texts == ["Heading\n\nReadable content"]


def test_matrix_fixture_processing():
    path = Path("datasets/naive_rag/oscar_movies/posts/oscar-the-matrix-1999.md")
    document = process_text(path.read_text(encoding="utf-8"), source_type="naive_rag_post")

    assert "The Matrix (1999)" in document.normalized_content
    assert "2000" in document.normalized_content
    assert document.statistics.heading_count >= 5
    assert document.metadata["source_references"]
