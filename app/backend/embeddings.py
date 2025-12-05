"""
Генерация эмбеддингов изображений с помощью OpenCLIP
"""
import os
import logging
import torch
import numpy as np
from PIL import Image
import open_clip

logger = logging.getLogger(__name__)

# Глобальные переменные для модели
_model = None
_preprocess = None
_device = None


def get_device():
    """Определение устройства (CPU/GPU)"""
    if torch.cuda.is_available():
        return torch.device("cuda")
    return torch.device("cpu")


def load_model():
    """Загрузка модели OpenCLIP"""
    global _model, _preprocess, _device
    
    if _model is not None:
        return _model, _preprocess, _device
    
    try:
        logger.info("Загрузка модели OpenCLIP ViT-L/14...")
        _device = get_device()
        logger.info(f"Используется устройство: {_device}")
        
        # Загрузка модели и предобработки
        _model, _, _preprocess = open_clip.create_model_and_transforms(
            "ViT-L-14",
            pretrained="openai"
        )
        _model = _model.to(_device)
        _model.eval()
        
        logger.info("Модель успешно загружена")
        return _model, _preprocess, _device
    except Exception as e:
        logger.error(f"Ошибка при загрузке модели: {e}")
        raise


def generate_embedding(image_path: str) -> list:
    """
    Генерация эмбеддинга для изображения
    
    Args:
        image_path: Путь к изображению
        
    Returns:
        Список из 768 float значений (эмбеддинг)
    """
    model, preprocess, device = load_model()
    
    try:
        # Загрузка и предобработка изображения
        image = Image.open(image_path).convert("RGB")
        image_tensor = preprocess(image).unsqueeze(0).to(device)
        
        # Генерация эмбеддинга
        with torch.no_grad():
            embedding = model.encode_image(image_tensor)
            embedding = embedding / embedding.norm(dim=-1, keepdim=True)  # Нормализация
            embedding = embedding.cpu().numpy()[0]
        
        # Преобразование в список float
        return embedding.tolist()
    
    except Exception as e:
        logger.error(f"Ошибка при генерации эмбеддинга для {image_path}: {e}")
        raise


def generate_embedding_from_bytes(image_bytes: bytes) -> list:
    """
    Генерация эмбеддинга из байтов изображения
    
    Args:
        image_bytes: Байты изображения
        
    Returns:
        Список из 768 float значений (эмбеддинг)
    """
    import io
    
    model, preprocess, device = load_model()
    
    try:
        # Загрузка изображения из байтов
        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        image_tensor = preprocess(image).unsqueeze(0).to(device)
        
        # Генерация эмбеддинга
        with torch.no_grad():
            embedding = model.encode_image(image_tensor)
            embedding = embedding / embedding.norm(dim=-1, keepdim=True)  # Нормализация
            embedding = embedding.cpu().numpy()[0]
        
        # Преобразование в список float
        return embedding.tolist()
    
    except Exception as e:
        logger.error(f"Ошибка при генерации эмбеддинга из байтов: {e}")
        raise

