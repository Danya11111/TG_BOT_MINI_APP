"""
Роутер для работы с товарами
"""
import os
import logging
import uuid
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pgvector.sqlalchemy import Vector

from app.backend.database import get_db
from app.backend.models import Item
from app.backend.embeddings import generate_embedding_from_bytes

logger = logging.getLogger(__name__)

router = APIRouter()

# Директория для хранения изображений
IMAGES_DIR = Path(os.getenv("IMAGES_DIR", "/data/images"))
IMAGES_DIR.mkdir(parents=True, exist_ok=True)


@router.post("/add")
async def add_item(
    image: UploadFile = File(...),
    article: str = Form(...),
    db: AsyncSession = Depends(get_db)
):
    """
    Добавление нового товара
    
    Args:
        image: Файл изображения
        article: Артикул товара
        db: Сессия базы данных
        
    Returns:
        Статус и ID добавленного товара
    """
    try:
        # Проверка типа файла
        if not image.content_type or not image.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="Файл должен быть изображением")
        
        # Чтение изображения
        image_bytes = await image.read()
        
        # Генерация уникального имени файла
        file_extension = Path(image.filename).suffix or ".jpg"
        unique_filename = f"{uuid.uuid4()}{file_extension}"
        image_path = IMAGES_DIR / unique_filename
        
        # Сохранение изображения
        with open(image_path, "wb") as f:
            f.write(image_bytes)
        
        logger.info(f"Изображение сохранено: {image_path}")
        
        # Генерация эмбеддинга
        logger.info("Генерация эмбеддинга...")
        embedding = generate_embedding_from_bytes(image_bytes)
        logger.info("Эмбеддинг сгенерирован")
        
        # Сохранение в БД
        relative_path = str(image_path)
        new_item = Item(
            article=article,
            image_path=relative_path,
            embedding=embedding
        )
        
        db.add(new_item)
        await db.commit()
        await db.refresh(new_item)
        
        logger.info(f"Товар добавлен: ID={new_item.id}, Article={article}")
        
        return {
            "status": "ok",
            "id": new_item.id,
            "article": new_item.article
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Ошибка при добавлении товара: {e}")
        raise HTTPException(status_code=500, detail=f"Ошибка при добавлении товара: {str(e)}")


@router.get("/list")
async def list_items(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """
    Получение списка товаров
    
    Args:
        skip: Количество пропущенных записей
        limit: Максимальное количество записей
        db: Сессия базы данных
        
    Returns:
        Список товаров
    """
    try:
        result = await db.execute(
            select(Item).offset(skip).limit(limit)
        )
        items = result.scalars().all()
        
        return {
            "items": [item.to_dict() for item in items],
            "total": len(items)
        }
    except Exception as e:
        logger.error(f"Ошибка при получении списка товаров: {e}")
        raise HTTPException(status_code=500, detail=f"Ошибка при получении списка: {str(e)}")

