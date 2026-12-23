from fastapi import APIRouter, HTTPException
from app.integrations.embeddings.schema import EmbedBatchRequest, EmbedRequest, EmbeddingResponse, EmbeddingStatusResponse, SimilarityRequest, SimilarityResponse
from app.integrations.embeddings.service import embed_items, similarity, status

router = APIRouter(prefix="/integrations/embeddings", tags=["embeddings"])


@router.get("/status", response_model=EmbeddingStatusResponse)
def get_status():
    return status()


@router.post("/embed", response_model=EmbeddingResponse)
def embed(request: EmbedRequest):
    try:
        return embed_items([request])
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from None
    except Exception:
        raise HTTPException(status_code=503, detail="Local embedding model is unavailable.") from None


@router.post("/embed-batch", response_model=EmbeddingResponse)
def embed_batch(request: EmbedBatchRequest):
    try:
        return embed_items(request.items)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from None
    except Exception:
        raise HTTPException(status_code=503, detail="Local embedding model is unavailable.") from None


@router.post("/similarity", response_model=SimilarityResponse)
def compare(request: SimilarityRequest):
    try:
        return similarity(request.text_a, request.text_b, request.texts, request.vector_a, request.vector_b)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from None
    except Exception:
        raise HTTPException(status_code=503, detail="Local embedding model is unavailable.") from None
