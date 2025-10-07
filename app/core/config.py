# app/core/config.py
from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "postgresql+asyncpg://postgres:SA-testing-1@localhost:5433/rag_db"

    # MinIO
    MINIO_ENDPOINT: str = "localhost:9000"
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin"
    MINIO_SECURE: bool = False  # False для локального MinIO без TLS
    MINIO_BUCKET: str = "rag-docs"

    # Redis / Celery
    REDIS_URL: str = "redis://localhost:6379/0"

    # API
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "RAG Fullstack"

    API_KEY_GIGACHAT: str = "Yjc2NWQ0YzgtY2FlNi00YTQzLWJkZWQtNjY3M2Y4YmYyZTQyOmJlYjY5ZWI0LTY2ZGQtNDVjNy05NGY1LTgxZmU4N2NmOWZkYw==" 

    LOCAL_EMBEDDING_PATH:str = './app/models/ru-en-RoSBERTa'
    EMBEDDING_MODEL:str = 'sberbank-ai/sbert_large_nlu_ru'
    EMBEDDING_DEVICE: str = "cpu"

    class Config:
        case_sensitive = True
        env_file = ".env"  # опционально

settings = Settings()