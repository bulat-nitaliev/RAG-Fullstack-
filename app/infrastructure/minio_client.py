# app/infrastructure/minio_client.py
from minio import Minio
from minio.error import S3Error
from io import BytesIO
from app.core.config import settings
import asyncio

class MinIOClient:
    def __init__(self):
        self.client = Minio(
            settings.MINIO_ENDPOINT,
            access_key=settings.MINIO_ACCESS_KEY,
            secret_key=settings.MINIO_SECRET_KEY,
            secure=settings.MINIO_SECURE,
        )
        self.bucket_name = settings.MINIO_BUCKET
        self._ensure_bucket()

    def _ensure_bucket(self):
        """Создаём бакет, если не существует"""
        if not self.client.bucket_exists(self.bucket_name):
            self.client.make_bucket(self.bucket_name)

    async def upload_file(self, bucket: str, object_name: str, data: BytesIO, length: int):
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(
            None,
            self.client.put_object,
            bucket,
            object_name,
            data,
            length
        )

    def download_file(self, bucket: str, object_name: str) -> bytes:
        response = self.client.get_object(bucket,object_name)
        
        try:
            return response.read()
        finally:
            response.close()
            response.release_conn()