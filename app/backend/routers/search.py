"""
Роутер для поиска похожих изображений
"""
import logging
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app.backend.database import get_db
from app.backend.models import Item
from app.backend.embeddings import generate_embedding_from_bytes

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("")
async def search_similar(
    image: UploadFile = File(...),
    limit: int = 5,
    db: AsyncSession = Depends(get_db)
):
    """
    Поиск похожих товаров по изображению
    
    Args:
        image: Файл изображения для поиска
        limit: Количество результатов (по умолчанию 5)
        db: Сессия базы данных
        
    Returns:
        Список похожих товаров с расстояниями
    """
    try:
        # Проверка типа файла
        if not image.content_type or not image.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="Файл должен быть изображением")
        
        # Чтение изображения
        image_bytes = await image.read()
        
        # Генерация эмбеддинга для запроса
        logger.info("Генерация эмбеддинга для поиска...")
        query_embedding = generate_embedding_from_bytes(image_bytes)
        logger.info("Эмбеддинг сгенерирован")
        
        # Поиск похожих товаров с использованием pgvector
        # Используем оператор <=> (cosine distance)
        # Выполнение поиска с использованием raw SQL для корректной работы с pgvector
        sql_query = text("""
            SELECT id, article, image_path, 
                   embedding <=> :query_vec::vector AS distance
            FROM items
            ORDER BY embedding <=> :query_vec::vector
            LIMIT :limit
        """)
        
        # Преобразование эмбеддинга в строку для PostgreSQL
        embedding_str = "[" + ",".join(map(str, query_embedding)) + "]"
        
        result = await db.execute(
            sql_query,
            {"query_vec": embedding_str, "limit": limit}
        )
        
        rows = result.fetchall()
        
        # Формирование ответа
        search_results = []
        for row in rows:
            item = await db.get(Item, row[0])
            if item:
                item_dict = item.to_dict()
                item_dict["distance"] = float(row[3])  # distance из SQL запроса
                search_results.append(item_dict)
        
        logger.info(f"Найдено {len(search_results)} похожих товаров")
        
        return {
            "results": search_results,
            "count": len(search_results)
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Ошибка при поиске: {e}")
        raise HTTPException(status_code=500, detail=f"Ошибка при поиске: {str(e)}")

