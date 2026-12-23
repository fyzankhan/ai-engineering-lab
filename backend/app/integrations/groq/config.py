from dataclasses import dataclass

from app.core.config import get_settings

AVAILABLE_MODELS = ("llama-3.1-8b-instant", "llama-3.3-70b-versatile", "openai/gpt-oss-20b")


@dataclass(frozen=True)
class GroqConfig:
    api_key: str | None
    model: str
    temperature: float
    max_tokens: int
    timeout: int
    max_retries: int

    @property
    def configured(self) -> bool:
        return bool(self.api_key)


def get_groq_config() -> GroqConfig:
    settings = get_settings()
    return GroqConfig(api_key=settings.groq_api_key, model=settings.groq_model, temperature=settings.groq_temperature, max_tokens=settings.groq_max_tokens, timeout=settings.groq_timeout, max_retries=settings.groq_max_retries)

