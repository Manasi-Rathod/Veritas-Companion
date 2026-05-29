from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    openai_api_key: str | None = None
    openai_chat_model: str = "gpt-4.1"
    openai_embedding_model: str = "text-embedding-3-small"
    preferred_translation: str = "WEB"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:5174,http://127.0.0.1:5174"

    base_dir: Path = Path(__file__).resolve().parents[1]
    csb_bible_pdf_path: Path = Path(__file__).resolve().parents[2] / "CSB_Pew_Bible_2nd_Printing.pdf"
    csb_bible_cache_path: Path = base_dir / "data" / "csb_pdf_pages.json"

    model_config = SettingsConfigDict(
        env_file=Path(__file__).resolve().parents[1] / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
