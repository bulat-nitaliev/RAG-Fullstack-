


from sqlalchemy import text

class VectorStore:
    def __init__(self, db):
        self.db = db

    async def similarity_search(self, query_embedding: list[float], k: int = 5):
        """
        Ищет k ближайших чанков по cosine similarity.
        pgvector автоматически использует cosine, если векторы нормализованы.
        """
        # Форматируем embedding как '[x1,x2,...,x1024]'
        emb_str = "[" + ",".join(map(str, query_embedding)) + "]"

        result = await self.db.execute(
            text(f"""
                SELECT content, document_id
                FROM chunks
                ORDER BY embedding <=> '{emb_str}'
                LIMIT {k}
            """),
            # {"query_emb": emb_str, "k": k}
        )
        return result.fetchall()