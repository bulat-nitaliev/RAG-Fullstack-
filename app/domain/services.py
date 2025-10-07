# app/domain/services.py
import uuid
from io import BytesIO
from app.infrastructure.minio_client import MinIOClient
from app.infrastructure.database import get_db
from app.tasks.ingestion import process_document_task
from fastapi import UploadFile
from app.domain.models import DocumentStatus
# app/domain/services.py
from typing import List
from app.infrastructure.embedding_service import EmbeddingService
from app.infrastructure.gigachat_client import GigaChatClient
from app.infrastructure.vector_store import VectorStore

class RAGService:
    def __init__(
        self,
        embedding_service: EmbeddingService,
        vector_store: VectorStore,
        llm_client: GigaChatClient
    ):
        self.embedding_service = embedding_service
        self.vector_store = vector_store
        self.llm_client = llm_client

    async def answer_question(self, question: str, top_k: int = 4) -> dict:
        # 1. Получаем эмбеддинг вопроса
        query_emb = self.embedding_service.embed_query(question)

        # 2. Ищем релевантные чанки
        results = await self.vector_store.similarity_search(query_emb, k=top_k)
        context = "\n\n".join([row.content for row in results])
        print(context)

        # 3. Формируем промпт
        system_prompt = (
            "Ты — помощник по документам. Отвечай ТОЛЬКО на основе предоставленного КОНТЕКСТА.\n"
            "Если в контексте нет информации для ответа, скажи: «Я не знаю».\n\n"
            f"КОНТЕКСТ:\n{context}"
        )

        # 4. Генерируем ответ
        answer = await self.llm_client.generate_answer(system_prompt, question)

        return {
            "question": question,
            "answer": answer,
            "context_used": bool(context.strip()),
            "sources_count": len(results)
        }
    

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