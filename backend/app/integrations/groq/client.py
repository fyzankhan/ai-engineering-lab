from langchain_core.language_models.chat_models import BaseChatModel
from langchain_groq import ChatGroq

from app.integrations.groq.config import GroqConfig


def build_client(config: GroqConfig, model: str, temperature: float, max_tokens: int) -> BaseChatModel:
    if not config.configured:
        raise RuntimeError("Groq is not configured")
    return ChatGroq(model=model, temperature=temperature, max_tokens=max_tokens, timeout=config.timeout, max_retries=config.max_retries, api_key=config.api_key)

