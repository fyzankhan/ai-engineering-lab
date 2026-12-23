import logging
import time
from uuid import uuid4

from langchain_core.messages import HumanMessage, SystemMessage

from app.integrations.groq.client import build_client
from app.integrations.groq.config import AVAILABLE_MODELS, get_groq_config
from app.integrations.groq.schema import GroqGenerateRequest, GroqGenerateResponse

logger = logging.getLogger(__name__)


class GroqServiceError(Exception):
    def __init__(self, message: str, status_code: int):
        super().__init__(message)
        self.status_code = status_code


def _tokens(response) -> tuple[int | None, int | None, int | None]:
    usage = getattr(response, "usage_metadata", None) or {}
    input_tokens = usage.get("input_tokens")
    output_tokens = usage.get("output_tokens")
    total_tokens = usage.get("total_tokens")
    metadata = getattr(response, "response_metadata", None) or {}
    provider_usage = metadata.get("token_usage") or metadata.get("usage") or {}
    input_tokens = input_tokens if input_tokens is not None else provider_usage.get("prompt_tokens", provider_usage.get("input_tokens"))
    output_tokens = output_tokens if output_tokens is not None else provider_usage.get("completion_tokens", provider_usage.get("output_tokens"))
    total_tokens = total_tokens if total_tokens is not None else provider_usage.get("total_tokens")
    if total_tokens is None and input_tokens is not None and output_tokens is not None:
        total_tokens = input_tokens + output_tokens
    return input_tokens, output_tokens, total_tokens


def _safe_error(exc: Exception) -> GroqServiceError:
    message = str(exc).casefold()
    if "rate limit" in message or "429" in message:
        return GroqServiceError("Groq rate limit reached. Please retry later.", 429)
    if "timeout" in message or "timed out" in message:
        return GroqServiceError("Groq request timed out.", 504)
    if "authentication" in message or "api key" in message or "401" in message:
        return GroqServiceError("Groq credentials were rejected.", 502)
    return GroqServiceError("Groq provider request failed.", 502)


def generate(request: GroqGenerateRequest) -> GroqGenerateResponse:
    config = get_groq_config()
    if not config.configured:
        raise GroqServiceError("Groq is not configured. Add GROQ_API_KEY to backend/.env.", 503)
    model = request.model or config.model
    if model not in AVAILABLE_MODELS:
        raise GroqServiceError("Unsupported Groq model.", 422)
    request_id = str(uuid4())
    started = time.perf_counter()
    logger.info("groq_generation_started", extra={"request_id": request_id, "integration": "groq", "model": model})
    try:
        client = build_client(config, model, request.temperature, request.max_tokens)
        response = client.invoke([SystemMessage(content=request.system_prompt), HumanMessage(content=request.user_prompt)])
    except Exception as exc:
        duration = (time.perf_counter() - started) * 1000
        error = _safe_error(exc)
        logger.warning("groq_generation_failed", extra={"request_id": request_id, "integration": "groq", "model": model, "duration_ms": round(duration, 2), "status_code": error.status_code})
        raise error from None
    duration = (time.perf_counter() - started) * 1000
    input_tokens, output_tokens, total_tokens = _tokens(response)
    metadata = getattr(response, "response_metadata", None) or {}
    finish_reason = metadata.get("finish_reason")
    logger.info("groq_generation_succeeded", extra={"request_id": request_id, "integration": "groq", "model": model, "duration_ms": round(duration, 2), "input_tokens": input_tokens, "output_tokens": output_tokens})
    return GroqGenerateResponse(request_id=request_id, response=str(response.content), model=model, input_tokens=input_tokens, output_tokens=output_tokens, total_tokens=total_tokens, latency_ms=round(duration, 2), finish_reason=finish_reason, response_metadata={key: value for key, value in metadata.items() if key not in {"token_usage"}})

