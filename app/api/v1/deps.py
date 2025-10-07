
from fastapi import Depends
from app.infrastructure.database import get_db
from app.infrastructure.minio_client import MinIOClient
from app.domain.services import DocumentService
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import settings
from app.infrastructure.embedding_service import EmbeddingService
from app.infrastructure.gigachat_client import GigaChatClient
from app.domain.services import RAGService
from app.infrastructure.vector_store import VectorStore


def get_minio_client() -> MinIOClient:
    return MinIOClient()


def get_document_service(
    db: AsyncSession = Depends(get_db),
    minio: MinIOClient = Depends(get_minio_client)
) -> DocumentService:
    return DocumentService(db=db, minio=minio)


def get_embedding_service() -> EmbeddingService:
    return EmbeddingService()


def get_gigachat_client() -> GigaChatClient:
    api_key = settings.API_KEY_GIGACHAT
    return GigaChatClient(api_key=api_key)


def get_rag_service(
    db: AsyncSession = Depends(get_db),
    embedder: EmbeddingService = Depends(get_embedding_service),
    llm: GigaChatClient = Depends(get_gigachat_client)
) -> RAGService:
    vector_store = VectorStore(db)
    return RAGService(
        embedding_service=embedder,
        vector_store=vector_store,
        llm_client=llm
    )