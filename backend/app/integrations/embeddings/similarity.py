import numpy as np


def _array(vector: list[float] | np.ndarray) -> np.ndarray:
    value = np.asarray(vector, dtype=np.float32)
    if value.ndim != 1 or value.size == 0:
        raise ValueError("Vector must be a non-empty one-dimensional array")
    if not np.isfinite(value).all():
        raise ValueError("Vector values must be finite")
    return value


def cosine_similarity(vector_a: list[float] | np.ndarray, vector_b: list[float] | np.ndarray) -> float:
    a, b = _array(vector_a), _array(vector_b)
    if a.shape != b.shape:
        raise ValueError("Vectors must have the same dimensions")
    denominator = float(np.linalg.norm(a) * np.linalg.norm(b))
    if denominator == 0:
        raise ValueError("Cosine similarity is undefined for a zero-norm vector")
    return float(np.clip(np.dot(a, b) / denominator, -1.0, 1.0))


def pairwise_similarity(vectors: list[list[float]]) -> list[list[float]]:
    arrays = [_array(vector) for vector in vectors]
    if not arrays:
        return []
    dimensions = arrays[0].shape
    if any(vector.shape != dimensions for vector in arrays):
        raise ValueError("Vectors must have the same dimensions")
    return [[cosine_similarity(left, right) for right in arrays] for left in arrays]
