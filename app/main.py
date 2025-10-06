
from fastapi import FastAPI
from app.core.config import settings
from app.core.logging import setup_logging
from app.api.v1.routes import router as api_router
from contextlib import asynccontextmanager
from app.infrastructure.database import engine
from app.domain.models import Base

# Настройка логов
setup_logging()

# @asynccontextmanager
# async def lifespan(app: FastAPI):
#     # Создаём таблицы при старте (только для dev!)
#     async with engine.begin() as conn:
#         await conn.run_sync(Base.metadata.create_all)
#     yield
    # Закрытие ресурсов (если нужно)

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    # lifespan=lifespan
)

app.include_router(api_router, prefix=settings.API_V1_STR)

@app.get("/health")
async def health_check():
    return {"status": "ok"}