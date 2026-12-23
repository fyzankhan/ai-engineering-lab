from fastapi import APIRouter, HTTPException

from app.integrations.groq.config import AVAILABLE_MODELS, get_groq_config
from app.integrations.groq.schema import GroqGenerateRequest, GroqGenerateResponse, GroqModelsResponse, GroqStatusResponse
from app.integrations.groq.service import GroqServiceError, generate

router = APIRouter(prefix="/integrations/groq", tags=["groq"])


@router.get("/status", response_model=GroqStatusResponse)
def status():
    config = get_groq_config()
    return {"configured": config.configured, "model": config.model, "message": "Groq is ready." if config.configured else "Groq is not configured. Add GROQ_API_KEY to backend/.env."}


@router.get("/models", response_model=GroqModelsResponse)
def models():
    return {"models": list(AVAILABLE_MODELS), "default_model": get_groq_config().model}


@router.post("/generate", response_model=GroqGenerateResponse)
def generate_text(request: GroqGenerateRequest):
    try:
        return generate(request)
    except GroqServiceError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from None

