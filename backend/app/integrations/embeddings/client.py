import threading
import time
from langchain_huggingface import HuggingFaceEmbeddings
from app.integrations.embeddings.config import EmbeddingConfig


class EmbeddingClient:
    def __init__(self, config: EmbeddingConfig):
        self.config = config
        self._client: HuggingFaceEmbeddings | None = None
        self._lock = threading.Lock()
        self.initialization_ms = 0.0
        self.initialization_error: str | None = None
        self.state = "not_loaded"

    def get_client(self) -> HuggingFaceEmbeddings:
        if self._client is not None:
            return self._client
        with self._lock:
            if self._client is None:
                self.state = "loading"
                started = time.perf_counter()
                try:
                    self._client = HuggingFaceEmbeddings(model_name=self.config.model_name, model_kwargs={"device": self.config.device}, encode_kwargs={"normalize_embeddings": self.config.normalize_embeddings, "batch_size": self.config.batch_size}, cache_folder=self.config.cache_folder)
                    self.initialization_ms = round((time.perf_counter() - started) * 1000, 2)
                    self.state = "ready"
                    self.initialization_error = None
                except Exception as exc:
                    self.initialization_ms = round((time.perf_counter() - started) * 1000, 2)
                    self.state = "failed"
                    self.initialization_error = str(exc)
                    raise
        return self._client

    def max_sequence_length(self) -> int | None:
        if self._client is None:
            return None
        return getattr(getattr(self._client, "_client", None), "max_seq_length", None)


_client: EmbeddingClient | None = None
_client_lock = threading.Lock()


def get_embedding_client() -> EmbeddingClient:
    global _client
    if _client is None:
        with _client_lock:
            if _client is None:
                from app.integrations.embeddings.config import get_embedding_config
                _client = EmbeddingClient(get_embedding_config())
    return _client
