# app/api/v1/routes.py
from fastapi import APIRouter, UploadFile, File, Depends,HTTPException
from app.domain.services import DocumentService,RAGService
from app.api.v1.deps import get_document_service, get_db, get_rag_service
from pydantic import BaseModel
from app.infrastructure.embedding_service import EmbeddingService
from app.infrastructure.vector_store import VectorStore


router = APIRouter()

@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    service: DocumentService = Depends(get_document_service)
):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files allowed")
    
    document = await service.upload_and_schedule_processing(file)
    return {"document_id": document.id, "filename": document.filename}




class QueryRequest(BaseModel):
    question: str

# @router.post("/query")
# async def query_rag(
#     request: QueryRequest,
#     db = Depends(get_db)
# ):
#     # 1. Получаем эмбеддинг вопроса
#     embedder = EmbeddingService()
#     print(request.question)
#     query_emb = embedder.embed_query(request.question)
    
#     # 2. Ищем релевантные чанки
#     vector_store = VectorStore(db)
#     results = await vector_store.similarity_search(query_emb, k=4)

#     # 3. Формируем контекст
#     context = "\n\n".join([row.content for row in results])
#     print(context)

#     # 4. Пока просто возвращаем контекст (без LLM)
#     return {
#         "question": request.question,
#         "context": context,
#         "sources": [row.document_id for row in results]
#     }


@router.post("/query")
async def query_rag(
    request: QueryRequest,
    rag:RAGService = Depends(get_rag_service)
):
    answer = await rag.answer_question(question=request.question, top_k=5)
    print(answer)

    
    return {
        "question": request.question,
        "answer": answer
    }