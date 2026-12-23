from fastapi import APIRouter, HTTPException

from app.shared.chunking.config import ChunkingConfig
from app.shared.chunking.schema import ChunkingRequest, ChunkingResponse
from app.shared.chunking.service import chunk_text

router = APIRouter(prefix="/chunking", tags=["chunking"])


@router.post("/split", response_model=ChunkingResponse)
def split_text(request: ChunkingRequest):
    try:
        return chunk_text(request.text, ChunkingConfig(strategy=request.strategy, chunk_size=request.chunk_size, chunk_overlap=request.chunk_overlap))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from None
