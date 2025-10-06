
from sqlalchemy import  String, DateTime, Enum, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, DeclarativeBase
from enum import Enum as PyEnum
from sqlalchemy.sql import func
from pgvector.sqlalchemy import Vector
from datetime import datetime


class Base(DeclarativeBase):
    id:Mapped[int] = mapped_column(primary_key=True, unique=True)


class Chunk(Base):
    __tablename__ = "chunks"

    document_id: Mapped[int] = mapped_column(ForeignKey("documents.id")) 
    content: Mapped[str] 
    embedding: Mapped[list[float]] = mapped_column(Vector(1024))

class DocumentStatus(str, PyEnum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class Document(Base):
    __tablename__ = "documents"

    filename: Mapped[str] = mapped_column(String(50))
    minio_path: Mapped[str] = mapped_column(String(150))
    status: Mapped[PyEnum] = mapped_column(Enum(DocumentStatus), default=DocumentStatus.PENDING)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())