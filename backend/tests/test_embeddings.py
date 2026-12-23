import numpy as np
from unittest.mock import patch

from app.integrations.embeddings.similarity import cosine_similarity, pairwise_similarity
from app.integrations.embeddings.service import embed_items
from app.integrations.embeddings.config import EmbeddingConfig
from app.integrations.embeddings.schema import EmbeddingInput
from tests.test_api import request


def test_embedding_status_does_not_load_model(client):
    response = request(client, "GET", "/api/v1/integrations/embeddings/status")
    assert response.status_code == 200
    assert response.json()["model_loaded"] is False
    assert response.json()["configuration"]["dimensions"] == 384


def test_cosine_similarity_utilities():
    assert cosine_similarity([1, 0], [1, 0]) == 1.0
    assert cosine_similarity([1, 0], [0, 1]) == 0.0
    assert pairwise_similarity([[1, 0], [0, 1]]) == [[1.0, 0.0], [0.0, 1.0]]


def test_cosine_similarity_rejects_invalid_vectors():
    try:
        cosine_similarity([0, 0], [1, 0])
    except ValueError as exc:
        assert "zero-norm" in str(exc)
    else:
        raise AssertionError("Expected zero norm to fail")


def test_embedding_batch_validation_with_mock_model():
    class FakeClient:
        def embed_documents(self, texts):
            return [[1.0] * 384 for _ in texts]

    class FakeWrapper:
        _client = object()
        initialization_ms = 0.0
        def get_client(self): return FakeClient()
        def max_sequence_length(self): return 128

    with patch("app.integrations.embeddings.service.get_embedding_client", return_value=FakeWrapper()), patch("app.integrations.embeddings.service.get_embedding_config", return_value=EmbeddingConfig("test", "cpu", 32, True, ".cache")):
        result = embed_items([EmbeddingInput(text="hello", source_id="source")])
    assert result.statistics.embedding_count == 1
    assert len(result.embeddings[0].vector) == 384
    assert result.embeddings[0].metadata == {}
