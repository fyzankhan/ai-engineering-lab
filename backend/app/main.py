import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.health import router as health_router
from app.api.modules import router as modules_router
from app.core.config import get_settings
from app.modules.naive_rag.categories.router import router as categories_router
from app.modules.naive_rag.posts.router import router as posts_router
from app.modules.naive_rag.blog.router import router as blog_router
from app.integrations.groq.router import router as groq_router
from app.modules.naive_rag.indexing.router import router as indexing_router
from app.shared.chunking.router import router as chunking_router
from app.integrations.embeddings.router import router as embeddings_router
from app.shared.text_processing.router import router as text_processing_router

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
settings = get_settings()
app = FastAPI(title=settings.app_name, version=settings.app_version)
app.add_middleware(CORSMiddleware, allow_origins=[settings.frontend_origin], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.include_router(health_router, prefix="/api/v1")
app.include_router(modules_router, prefix="/api/v1")
app.include_router(categories_router, prefix="/api/v1/naive-rag")
app.include_router(posts_router, prefix="/api/v1/naive-rag")
app.include_router(blog_router, prefix="/api/v1/naive-rag")
app.include_router(groq_router, prefix="/api/v1")
app.include_router(indexing_router, prefix="/api/v1/naive-rag")
app.include_router(chunking_router, prefix="/api/v1")
app.include_router(embeddings_router, prefix="/api/v1")
app.include_router(text_processing_router, prefix="/api/v1")


@app.get("/", tags=["root"])
def root() -> dict[str, str]:
    return {"name": settings.app_name, "version": settings.app_version, "status": "running"}

