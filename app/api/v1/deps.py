
from fastapi import Depends
from app.infrastructure.database import get_db
from app.infrastructure.minio_client import MinIOClient
from app.domain.services import DocumentService
from sqlalchemy.ext.asyncio import AsyncSession

def get_minio_client() -> MinIOClient:
    return MinIOClient()

def get_document_service(
    db: AsyncSession = Depends(get_db),
    minio: MinIOClient = Depends(get_minio_client)
) -> DocumentService:
    return DocumentService(db=db, minio=minio)