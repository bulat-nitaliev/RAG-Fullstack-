# app/domain/services.py
import uuid
from io import BytesIO
from app.infrastructure.minio_client import MinIOClient
from app.infrastructure.database import get_db
from app.tasks.ingestion import process_document_task
from fastapi import UploadFile
from app.domain.models import DocumentStatus

class DocumentService:
    def __init__(self, db, minio: MinIOClient):
        self.db = db
        self.minio = minio

    async def upload_and_schedule_processing(self, file: UploadFile):
        # 1. Генерируем уникальное имя
        ext = file.filename.split(".")[-1]
        object_name = f"documents/{uuid.uuid4()}.{ext}"

        # 2. Читаем содержимое
        contents = await file.read()

        # 3. Загружаем в MinIO
        await self.minio.upload_file(
            bucket="rag-docs",
            object_name=object_name,
            data=BytesIO(contents),
            length=len(contents)
        )

        # 4. Сохраняем в БД
        from app.domain.models import Document
        doc = Document(
            filename=file.filename,
            minio_path=object_name,
            status=DocumentStatus.PENDING
        )
        self.db.add(doc)
        await self.db.commit()
        await self.db.refresh(doc)

        # 5. Запускаем Celery задачу
        process_document_task.delay(doc.id)

        return doc