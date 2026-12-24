from fastapi import APIRouter, HTTPException

from app.shared.text_processing.schema import ProcessedDocument, TextProcessingRequest
from app.shared.text_processing.service import process_text


router = APIRouter(prefix="/text-processing", tags=["text-processing"])


@router.post("/normalize", response_model=ProcessedDocument)
def normalize(request: TextProcessingRequest) -> ProcessedDocument:
    try:
        return process_text(
            request.raw_content,
            document_id=request.document_id,
            source_type=request.source_type,
            source_id=request.source_id,
            title=request.title,
            metadata=request.metadata,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from None
