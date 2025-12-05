"""
FastAPI Backend для поиска похожих изображений товаров
"""
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.backend.database import init_db
from app.backend.routers import items, search

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Инициализация при старте и очистка при остановке"""
    logger.info("Инициализация базы данных...")
    await init_db()
    logger.info("База данных инициализирована")
    yield
    logger.info("Приложение остановлено")


app = FastAPI(
    title="Image Similarity Search API",
    description="API для поиска похожих изображений товаров",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключение роутеров
app.include_router(items.router, prefix="/api/items", tags=["items"])
app.include_router(search.router, prefix="/api/search", tags=["search"])


@app.get("/")
async def root():
    """Корневой endpoint"""
    return {"status": "ok", "message": "Image Similarity Search API"}


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy"}

