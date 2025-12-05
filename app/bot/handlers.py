"""
Обработчики сообщений Telegram-бота
"""
import os
import logging
import aiohttp
from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

from app.bot.states import AddItemStates

logger = logging.getLogger(__name__)

router = Router()

# URL backend API
BACKEND_URL = os.getenv("BACKEND_URL", "http://backend:8000")


@router.message(Command("start"))
async def cmd_start(message: Message):
    """Обработчик команды /start"""
    await message.answer(
        "👋 Привет! Я бот для поиска похожих товаров.\n\n"
        "📝 <b>Добавить товар:</b> /add\n"
        "🔍 <b>Найти товар:</b> Отправь фото товара\n"
        "📋 <b>Список товаров:</b> /list\n"
        "ℹ️ <b>Помощь:</b> /help"
    )


@router.message(Command("help"))
async def cmd_help(message: Message):
    """Обработчик команды /help"""
    await message.answer(
        "📖 <b>Справка по использованию бота:</b>\n\n"
        "1️⃣ <b>Добавление товара:</b>\n"
        "   • Используй команду /add\n"
        "   • Отправь фото товара\n"
        "   • Введи артикул товара\n\n"
        "2️⃣ <b>Поиск товара:</b>\n"
        "   • Просто отправь фото товара\n"
        "   • Бот найдет 5 самых похожих товаров\n\n"
        "3️⃣ <b>Список товаров:</b>\n"
        "   • Используй команду /list\n"
        "   • Получишь список всех добавленных товаров"
    )


@router.message(Command("add"))
async def cmd_add(message: Message, state: FSMContext):
    """Обработчик команды /add - начало процесса добавления товара"""
    await message.answer(
        "📸 Отправь фото товара, который хочешь добавить."
    )
    await state.set_state(AddItemStates.waiting_for_image)


@router.message(Command("list"))
async def cmd_list(message: Message):
    """Обработчик команды /list - получение списка товаров"""
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{BACKEND_URL}/api/items/list") as response:
                if response.status == 200:
                    data = await response.json()
                    items = data.get("items", [])
                    
                    if not items:
                        await message.answer("📭 Список товаров пуст.")
                        return
                    
                    # Формирование сообщения со списком
                    text = "📋 <b>Список товаров:</b>\n\n"
                    for item in items[:20]:  # Ограничение до 20 товаров
                        text += f"• ID: {item['id']} | Артикул: {item['article']}\n"
                    
                    if len(items) > 20:
                        text += f"\n... и еще {len(items) - 20} товаров"
                    
                    await message.answer(text)
                else:
                    await message.answer("❌ Ошибка при получении списка товаров.")
    except Exception as e:
        logger.error(f"Ошибка при получении списка: {e}")
        await message.answer("❌ Произошла ошибка при получении списка товаров.")


@router.message(AddItemStates.waiting_for_image, F.photo)
async def process_image_for_add(message: Message, state: FSMContext):
    """Обработка фото для добавления товара"""
    try:
        # Получение фото наибольшего размера
        photo = message.photo[-1]
        file_info = await message.bot.get_file(photo.file_id)
        
        # Сохранение file_id для дальнейшего использования
        await state.update_data(photo_file_id=photo.file_id)
        await state.update_data(file_path=file_info.file_path)
        
        await message.answer("✍️ Теперь введи артикул товара:")
        await state.set_state(AddItemStates.waiting_for_article)
    
    except Exception as e:
        logger.error(f"Ошибка при обработке фото: {e}")
        await message.answer("❌ Ошибка при обработке фото. Попробуй еще раз.")
        await state.clear()


@router.message(AddItemStates.waiting_for_image)
async def process_invalid_image(message: Message):
    """Обработка некорректного сообщения (не фото)"""
    await message.answer("❌ Пожалуйста, отправь фото товара.")


@router.message(AddItemStates.waiting_for_article)
async def process_article(message: Message, state: FSMContext):
    """Обработка артикула и отправка данных на backend"""
    try:
        article = message.text.strip()
        if not article:
            await message.answer("❌ Артикул не может быть пустым. Введи артикул:")
            return
        
        # Получение данных о фото из состояния
        data = await state.get_data()
        photo_file_id = data.get("photo_file_id")
        
        if not photo_file_id:
            await message.answer("❌ Ошибка: фото не найдено. Начни заново с /add")
            await state.clear()
            return
        
        # Скачивание фото
        file_info = await message.bot.get_file(photo_file_id)
        file_path = file_info.file_path
        
        # Получение файла через Telegram API
        file_url = f"https://api.telegram.org/file/bot{message.bot.token}/{file_path}"
        
        await message.answer("⏳ Обработка...")
        
        # Отправка на backend
        async with aiohttp.ClientSession() as session:
            async with session.get(file_url) as file_response:
                if file_response.status != 200:
                    raise Exception("Не удалось скачать фото")
                
                image_data = await file_response.read()
                
                # Отправка на backend
                form_data = aiohttp.FormData()
                form_data.add_field('image', image_data, filename='image.jpg', content_type='image/jpeg')
                form_data.add_field('article', article)
                
                async with session.post(f"{BACKEND_URL}/api/items/add", data=form_data) as response:
                    if response.status == 200:
                        result = await response.json()
                        await message.answer(
                            f"✅ Товар успешно добавлен!\n"
                            f"📦 ID: {result['id']}\n"
                            f"🏷️ Артикул: {result['article']}"
                        )
                    else:
                        error_text = await response.text()
                        logger.error(f"Ошибка backend: {error_text}")
                        await message.answer("❌ Ошибка при добавлении товара на сервере.")
        
        await state.clear()
    
    except Exception as e:
        logger.error(f"Ошибка при добавлении товара: {e}")
        await message.answer("❌ Произошла ошибка при добавлении товара. Попробуй еще раз.")
        await state.clear()


@router.message(F.photo)
async def process_search_image(message: Message, state: FSMContext):
    """Обработка фото для поиска похожих товаров"""
    # Проверка, не находится ли пользователь в процессе добавления товара
    current_state = await state.get_state()
    if current_state == AddItemStates.waiting_for_image.state:
        # Если пользователь в процессе добавления, пропускаем этот обработчик
        return
    
    try:
        # Получение фото наибольшего размера
        photo = message.photo[-1]
        file_info = await message.bot.get_file(photo.file_id)
        file_path = file_info.file_path
        
        await message.answer("🔍 Ищу похожие товары...")
        
        # Скачивание фото
        file_url = f"https://api.telegram.org/file/bot{message.bot.token}/{file_path}"
        
        # Отправка на backend для поиска
        async with aiohttp.ClientSession() as session:
            async with session.get(file_url) as file_response:
                if file_response.status != 200:
                    raise Exception("Не удалось скачать фото")
                
                image_data = await file_response.read()
                
                # Отправка на backend
                form_data = aiohttp.FormData()
                form_data.add_field('image', image_data, filename='image.jpg', content_type='image/jpeg')
                
                async with session.post(f"{BACKEND_URL}/api/search", data=form_data) as response:
                    if response.status == 200:
                        result = await response.json()
                        results = result.get("results", [])
                        
                        if not results:
                            await message.answer("😔 Похожих товаров не найдено.")
                            return
                        
                        # Формирование ответа
                        text = f"🔍 <b>Найдено похожих товаров: {len(results)}</b>\n\n"
                        
                        for idx, item in enumerate(results, 1):
                            distance = item.get("distance", 0)
                            similarity = max(0, (1 - distance) * 100)  # Преобразование расстояния в процент
                            text += (
                                f"{idx}. 🏷️ Артикул: <b>{item['article']}</b>\n"
                                f"   📊 Схожесть: {similarity:.1f}%\n"
                                f"   🆔 ID: {item['id']}\n\n"
                            )
                        
                        await message.answer(text)
                        
                        # Отправка фото найденных товаров (если доступны)
                        for item in results[:3]:  # Отправляем максимум 3 фото
                            try:
                                image_url = f"{BACKEND_URL}{item['image_url']}"
                                async with session.get(image_url) as img_response:
                                    if img_response.status == 200:
                                        img_data = await img_response.read()
                                        await message.answer_photo(
                                            photo=img_data,
                                            caption=f"Артикул: {item['article']}"
                                        )
                            except Exception as e:
                                logger.warning(f"Не удалось отправить фото для товара {item['id']}: {e}")
                    
                    else:
                        error_text = await response.text()
                        logger.error(f"Ошибка backend: {error_text}")
                        await message.answer("❌ Ошибка при поиске на сервере.")
    
    except Exception as e:
        logger.error(f"Ошибка при поиске: {e}")
        await message.answer("❌ Произошла ошибка при поиске. Попробуй еще раз.")


@router.message()
async def process_unknown_message(message: Message):
    """Обработка неизвестных сообщений"""
    await message.answer(
        "❓ Не понимаю эту команду.\n\n"
        "Используй /help для получения справки."
    )

