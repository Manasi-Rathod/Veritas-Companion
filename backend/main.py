from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes import chat, evaluation, health, validate
from utils.settings import get_settings

settings = get_settings()

app = FastAPI(
    title="Veritas Companion API",
    description="RAG-powered Christianity-focused AI assistant.",
    version="1.0.0",
)

origins = [origin.strip() for origin in settings.cors_origins.split(",") if origin.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(chat.router)
app.include_router(evaluation.router)
app.include_router(validate.router)
