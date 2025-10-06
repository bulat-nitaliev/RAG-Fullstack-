
from app.infrastructure.database import SessionLocal
from app.infrastructure.minio_client import MinIOClient
from app.infrastructure.embedding_service import EmbeddingService
from app.domain.models import Document, DocumentStatus
from langchain.text_splitter import RecursiveCharacterTextSplitter
from io import BytesIO
import fitz 
import numpy as np
from app.worker import celery_app as celery
import re
from app.core.config import settings



def extract_text_from_pdf(pdf_bytes: bytes):
    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
      text = ""
      for page in doc:
          text += page.get_text()
      return text
    

def clean_text(text: str) -> str:
    text = re.sub(r'\u00A0', ' ', text)
    text = re.sub(r'[^\S\r\n]+', ' ', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = '\n'.join(line.strip() for line in text.split('\n'))
    return text.strip()




@celery.task(bind=True, max_retries=1)
def process_document_task(self, document_id: int):
    db = SessionLocal()
    try:
        doc = db.query(Document).filter(Document.id == document_id).first()
        if not doc:
            return

        doc.status = DocumentStatus.PROCESSING
        db.commit()

        # 1. Скачать из MinIO
        minio = MinIOClient()
        file_data =  minio.download_file("rag-docs", doc.minio_path)

        # 2. Извлечь текст (лучше unstructured)
        elements = extract_text_from_pdf(BytesIO(file_data))
        text = clean_text(elements)

        # 3. Разбить на чанки
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=512,
            chunk_overlap=50,
            separators=["\n\n", "\n", ". ", "!", "?", " ", ""]
        )
        chunks = splitter.split_text(text)

        # 4. Получить эмбеддинги (пример с sentence-transformers)
        # from sentence_transformers import SentenceTransformer
        # model = SentenceTransformer('all-MiniLM-L6-v2')  # или кэшируй глобально
        # embeddings = model.encode(chunks).tolist()
        
        embedder = EmbeddingService()
    
        embeddings = embedder.embed_documents(chunks)
        print(len(chunks))
        print(len(embeddings))

        from app.domain.models import Chunk
        db.bulk_save_objects([
            Chunk(document_id=document_id, content=txt, embedding=emb)
            for txt, emb in zip(chunks, embeddings)
        ])
        db.commit()

        doc.status = DocumentStatus.COMPLETED
        db.commit()

    except Exception as e:
        db.rollback()
        doc.status = DocumentStatus.FAILED
        db.commit()
        raise self.retry(exc=e, countdown=60)
    finally:
        db.close()