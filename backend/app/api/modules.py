from fastapi import APIRouter

router = APIRouter(tags=["modules"])
MODULES = [{"id": "01", "slug": "naive-rag", "name": "Naive RAG", "application": "AI-Powered Blog Platform", "status": "planned"}]


@router.get("/modules")
def modules() -> dict[str, object]:
    return {"total_planned": 12, "total_registered": len(MODULES), "modules": MODULES}

