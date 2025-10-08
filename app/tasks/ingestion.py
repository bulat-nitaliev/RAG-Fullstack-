
from app.infrastructure.database import SessionLocal
from app.infrastructure.minio_client import MinIOClient
from app.infrastructure.embedding_service import EmbeddingService
from app.domain.models import Document, DocumentStatus
from langchain.text_splitter import RecursiveCharacterTextSplitter
from io import BytesIO
import fitz 
from app.worker import celery_app as celery
import re



def extract_text_from_pdf(pdf_bytes: bytes):
    with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
      text = ""
      for page in doc:
          text += page.get_text()
      return text
    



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
        # text = clean_text(elements)

        
        embedder = EmbeddingService()

        splitter = RecursiveCharacterTextSplitter.from_huggingface_tokenizer(
                tokenizer=embedder._model.tokenizer,  # ← если у тебя есть доступ к tokenizer
                chunk_size=150,        # токенов!
                chunk_overlap=30,
                separators=["\n\n", "\n", ". ", "! ", "? ", " ", ""]
            )

        chunks = splitter.split_text(elements)
     
    
        embeddings = embedder.embed_documents(chunks)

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