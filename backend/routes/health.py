from fastapi import APIRouter
from rag.pdf_bible import get_csb_page_count
from services.rag_service import get_vector_store
from utils.settings import get_settings

router = APIRouter(tags=["health"])


@router.get("/health")
def health() -> dict:
    settings = get_settings()
    store = get_vector_store()
    return {
        "status": "ok",
        "chat_model": settings.openai_chat_model,
        "embedding_model": settings.openai_embedding_model,
        "chunks": len(store.chunks),
        "csb_pdf_pages": get_csb_page_count(),
    }
