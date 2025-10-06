# app/infrastructure/embedding_service.py
import logging
import os
from sentence_transformers import SentenceTransformer
from app.core.config import settings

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