

# app/infrastructure/embedding_service.py
import logging
import os
from sentence_transformers import SentenceTransformer
from app.core.config import settings

from app.infrastructure.embedding_service import EmbeddingService
from langchain.text_splitter import RecursiveCharacterTextSplitter
from io import BytesIO
import fitz 
import re



def extract_text_from_pdf(pdf_bytes: bytes):
    with fitz.open('C:\\Users\\Nitaliev_BB\\Downloads\\Гайд по разработке микросервиса.pdf') as doc:
      text = ""
      for page in doc:
          text += page.get_text()
      return text
    

logger = logging.getLogger(__name__)

class EmbeddingService:
    _instance = None
    _model = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(EmbeddingService, cls).__new__(cls)
            cls._instance._load_model()
        return cls._instance

    def _load_model(self):
        model_path = settings.EMBEDDING_MODEL

        self._model = SentenceTransformer(
            model_path,
            device=settings.EMBEDDING_DEVICE  # "cpu" или "cuda"
        )
        # Важно: нормализуем вручную при кодировании
        logger.info("✅ Embedding model loaded.")

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        """Возвращает список эмбеддингов для списка текстов."""
        embeddings = self._model.encode(
            texts,
            convert_to_numpy=True,
            normalize_embeddings=True  # ← критично для cosine similarity в pgvector
        )
        return embeddings.tolist()

    def embed_query(self, text: str) -> list[float]:
        """Возвращает эмбеддинг для одного запроса."""
        # encode всегда принимает список
        embedding = self._model.encode(
            [text],
            convert_to_numpy=True,
            normalize_embeddings=True
        )
        return embedding[0].tolist()  # берем первый (и единственный) вектор


def clean_text(text: str) -> str:
    # Удаляем неразрывные пробелы
    # text = text.replace('\u00A0', ' ')
    # Удаляем лишние пробелы ВНУТРИ строк, но сохраняем абзацы
    # text = re.sub(r'[ \t]+', ' ', text)  # множественные пробелы → один
    # text = re.sub(r'\n[ \t]+', '\n', text)  # пробелы после \n → убрать
    # Сжимаем >2 переносов в 2 (сохраняем структуру!)
    # text = re.sub(r'\n{3,}', '\n\n', text)
    # Убираем пробелы в начале/конце
    # text = text.strip()
    return text




with fitz.open('C:\\Users\\Nitaliev_BB\\Downloads\\Гайд по разработке микросервиса.pdf') as doc:
      text = ""
      for page in doc:
          text += page.get_text()
     
print('open')

# elements = extract_text_from_pdf(BytesIO(file_data))
# text = clean_text(text)
# print('clean_text')


embedder = EmbeddingService()
print(embedder._model.tokenizer , '------------- > embedder._model.tokenizer')

splitter = RecursiveCharacterTextSplitter.from_huggingface_tokenizer(
        tokenizer=embedder._model.tokenizer,  # ← если у тебя есть доступ к tokenizer
        chunk_size=150,        # токенов!
        chunk_overlap=30,
        separators=["\n\n", "\n", ". ", "! ", "? ", " ", ""]
    )
print('splitter')
chunks = splitter.split_text(text)
print('chunks', *chunks[:1])


embeddings = embedder.embed_documents(chunks)

