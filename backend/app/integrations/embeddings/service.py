import hashlib
import time
from uuid import uuid4
import numpy as np
from app.integrations.embeddings.client import get_embedding_client
from app.integrations.embeddings.config import get_embedding_config
from app.integrations.embeddings.schema import EmbeddingItem, EmbeddingResponse, EmbeddingStatistics, EmbeddingStatusResponse, SimilarityResponse
from app.integrations.embeddings.similarity import cosine_similarity, pairwise_similarity


def _token_info(client, text: str) -> tuple[int | None, bool]:
    tokenizer = getattr(getattr(client, "_client", None), "tokenizer", None)
    max_length = getattr(getattr(client, "_client", None), "max_seq_length", None)
    if tokenizer is None:
        return None, False
    try:
        count = len(tokenizer.encode(text, add_special_tokens=True, truncation=False))
        return count, bool(max_length and count > max_length)
    except Exception:
        return None, False


def status() -> EmbeddingStatusResponse:
    config = get_embedding_config()
    client = get_embedding_client()
    return EmbeddingStatusResponse(configured=True, state=client.state, model_loaded=client._client is not None, initialization_error=client.initialization_error, configuration={"model_name": config.model_name, "device": config.device, "dimensions": config.dimensions, "batch_size": config.batch_size, "normalize_embeddings": config.normalize_embeddings, "max_sequence_length": client.max_sequence_length(), "cache_dir": config.cache_folder})


def embed_items(items, source_batch_size: int | None = None) -> EmbeddingResponse:
    if not items:
        raise ValueError("At least one text is required")
    config = get_embedding_config()
    if len(items) > 256:
        raise ValueError("Embedding batch cannot exceed 256 items")
    client_wrapper = get_embedding_client()
    client = client_wrapper.get_client()
    started = time.perf_counter()
    vectors = client.embed_documents([item.text for item in items])
    duration = round((time.perf_counter() - started) * 1000, 2)
    array = np.asarray(vectors, dtype=np.float32)
    if array.ndim != 2 or array.shape[1] != config.dimensions:
        raise ValueError(f"Expected vectors with {config.dimensions} dimensions")
    if not np.isfinite(array).all():
        raise ValueError("Generated vectors contain non-finite values")
    embeddings = []
    truncated_count = 0
    for item, vector in zip(items, array.tolist(), strict=True):
        token_count, truncated = _token_info(client_wrapper, item.text)
        truncated_count += int(truncated)
        identity = f"{item.source_id or ''}:{item.chunk_id or ''}:{config.model_name}:{config.dimensions}:{config.normalize_embeddings}:{item.text}"
        embeddings.append(EmbeddingItem(embedding_id=hashlib.sha256(identity.encode("utf-8")).hexdigest(), source_id=item.source_id, chunk_id=item.chunk_id, content=item.text, model_name=config.model_name, dimensions=config.dimensions, vector=vector, character_count=len(item.text), token_count=token_count, truncated=truncated, vector_norm=round(float(np.linalg.norm(vector)), 6), metadata=item.metadata))
    values = array.flatten()
    stats = EmbeddingStatistics(embedding_count=len(embeddings), dimensions=config.dimensions, batch_size=source_batch_size or config.batch_size, total_duration_ms=duration, model_initialization_ms=client_wrapper.initialization_ms, average_duration_ms=round(duration / len(embeddings), 4), embeddings_per_second=round(len(embeddings) / (duration / 1000), 2) if duration else 0, minimum_value=round(float(values.min()), 8), maximum_value=round(float(values.max()), 8), mean_value=round(float(values.mean()), 8), average_vector_norm=round(float(np.linalg.norm(array, axis=1).mean()), 6), truncated_input_count=truncated_count)
    return EmbeddingResponse(configuration={"model_name": config.model_name, "device": config.device, "dimensions": config.dimensions, "batch_size": config.batch_size, "normalize_embeddings": config.normalize_embeddings, "max_sequence_length": client_wrapper.max_sequence_length(), "cache_dir": config.cache_folder}, embeddings=embeddings, statistics=stats)


def embed_query(text: str) -> list[float]:
    if not text.strip():
        raise ValueError("Query text must not be empty")
    return get_embedding_client().get_client().embed_query(text)


def similarity(text_a=None, text_b=None, texts=None, vector_a=None, vector_b=None) -> SimilarityResponse:
    started = time.perf_counter()
    if texts:
        vectors = [embed_query(text) for text in texts]
        scores = pairwise_similarity(vectors)
        return SimilarityResponse(score=None, scores=scores, dimensions=len(vectors[0]), latency_ms=round((time.perf_counter() - started) * 1000, 2))
    if vector_a is None or vector_b is None:
        if not text_a or not text_b:
            raise ValueError("Provide text_a and text_b or vector_a and vector_b")
        vector_a, vector_b = embed_query(text_a), embed_query(text_b)
    return SimilarityResponse(score=round(cosine_similarity(vector_a, vector_b), 8), scores=None, dimensions=len(vector_a), latency_ms=round((time.perf_counter() - started) * 1000, 2))
