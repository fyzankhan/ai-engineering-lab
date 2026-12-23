from unittest.mock import patch

from langchain_core.messages import AIMessage

from app.integrations.groq.config import GroqConfig
from app.integrations.groq.service import GroqServiceError
from app.integrations.groq.service import generate
from app.integrations.groq.schema import GroqGenerateRequest
from tests.test_api import request


def configured():
    return GroqConfig("test-key", "llama-3.1-8b-instant", 0.0, 512, 30, 1)


def test_groq_status_and_models_are_available_without_credentials(client):
    with patch("app.integrations.groq.router.get_groq_config", return_value=GroqConfig(None, "llama-3.1-8b-instant", 0.0, 512, 30, 1)):
        status = request(client, "GET", "/api/v1/integrations/groq/status")
        models = request(client, "GET", "/api/v1/integrations/groq/models")
    assert status.status_code == 200
    assert status.json()["configured"] is False
    assert "llama-3.1-8b-instant" in models.json()["models"]


def test_groq_generate_returns_sanitized_not_configured_error(client):
    with patch("app.integrations.groq.service.get_groq_config", return_value=GroqConfig(None, "llama-3.1-8b-instant", 0.0, 512, 30, 1)):
        response = request(client, "POST", "/api/v1/integrations/groq/generate", json={"user_prompt": "Hello"})
    assert response.status_code == 503
    assert "GROQ_API_KEY" in response.json()["detail"]


def test_groq_generate_returns_response_and_usage_metadata(client):
    class FakeClient:
        def invoke(self, messages):
            assert messages[0].content == "You are a helpful assistant."
            assert messages[1].content == "Hello"
            return AIMessage(content="Hi there", usage_metadata={"input_tokens": 2, "output_tokens": 3, "total_tokens": 5}, response_metadata={"finish_reason": "stop"})

    with patch("app.integrations.groq.service.get_groq_config", return_value=configured()), patch("app.integrations.groq.service.build_client", return_value=FakeClient()):
        response = request(client, "POST", "/api/v1/integrations/groq/generate", json={"user_prompt": "Hello"})
    assert response.status_code == 200
    assert response.json()["response"] == "Hi there"
    assert response.json()["total_tokens"] == 5
    assert response.json()["finish_reason"] == "stop"


def test_groq_generate_rejects_unsupported_model(client):
    with patch("app.integrations.groq.service.get_groq_config", return_value=configured()):
        response = request(client, "POST", "/api/v1/integrations/groq/generate", json={"model": "not-a-model", "user_prompt": "Hello"})
    assert response.status_code == 422


def test_groq_provider_failures_are_sanitized():
    with patch("app.integrations.groq.service.get_groq_config", return_value=configured()), patch("app.integrations.groq.service.build_client", side_effect=RuntimeError("429 rate limit secret")):
        try:
            generate(GroqGenerateRequest(user_prompt="Hello"))
        except GroqServiceError as exc:
            assert exc.status_code == 429
            assert "secret" not in str(exc)
        else:
            raise AssertionError("Expected GroqServiceError")
