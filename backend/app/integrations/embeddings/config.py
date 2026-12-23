from dataclasses import dataclass
from app.core.config import get_settings


@dataclass(frozen=True)
class EmbeddingConfig:
    model_name: str
    device: str
    batch_size: int
    normalize_embeddings: bool
    cache_folder: str
    dimensions: int = 384


def get_embedding_config() -> EmbeddingConfig:
    settings = get_settings()
    return EmbeddingConfig(settings.embedding_model, settings.embedding_device, settings.embedding_batch_size, settings.embedding_normalize, settings.embedding_cache_dir)
