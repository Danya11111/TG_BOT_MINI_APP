# Telegram Bot + Image Similarity Search

Полнофункциональный Telegram-бот и backend-сервис для поиска похожих изображений товаров с использованием локальных open-source моделей.

## 🚀 Особенности

- ✅ Полностью локальная работа (без зарубежных API)
- ✅ OpenCLIP (ViT-L/14) для генерации эмбеддингов
- ✅ PostgreSQL + pgvector для векторного поиска
- ✅ FastAPI backend
- ✅ Aiogram Telegram-бот
- ✅ Docker + Docker Compose для развертывания
- ✅ Nginx как reverse proxy

## 📋 Требования

- Docker и Docker Compose
- Telegram Bot Token (получить у [@BotFather](https://t.me/BotFather))

## 🛠 Установка и запуск

> 💡 **Развертывание на сервере?** См. [DEPLOY.md](DEPLOY.md) для полной инструкции или [DEPLOY_CLOUD_RU.md](DEPLOY_CLOUD_RU.md) для Cloud.ru

### 1. Клонирование и настройка

```bash
# Клонируйте репозиторий
git clone <repository_url>
cd TG_BOT_MINI_APP

# Создайте файл .env на основе .env.example
cp .env.example .env

# Отредактируйте .env и укажите ваш BOT_TOKEN
nano .env
```

### 2. Запуск через Docker Compose

```bash
cd docker
docker-compose up -d
```

### 3. Проверка работы

- Backend API: http://localhost/api/health
- Telegram-бот: найдите вашего бота в Telegram и отправьте `/start`

## 📖 Использование бота

### Команды бота

- `/start` - Начать работу с ботом
- `/help` - Справка по использованию
- `/add` - Добавить новый товар
- `/list` - Показать список всех товаров

### Добавление товара

1. Отправьте команду `/add`
2. Отправьте фото товара
3. Введите артикул товара

Бот сохранит товар в базу данных и сгенерирует эмбеддинг изображения.

### Поиск товара

1. Просто отправьте фото товара боту
2. Бот найдет 5 самых похожих товаров и покажет их артикулы и фото

## 🔌 API Endpoints

### POST /api/items/add

Добавление нового товара.

**Параметры:**
- `image` (multipart/form-data) - файл изображения
- `article` (form-data) - артикул товара

**Ответ:**
```json
{
  "status": "ok",
  "id": 123,
  "article": "A123"
}
```

### POST /api/search

Поиск похожих товаров.

**Параметры:**
- `image` (multipart/form-data) - файл изображения для поиска

**Ответ:**
```json
{
  "results": [
    {
      "id": 1,
      "article": "A123",
      "image_path": "/data/images/uuid.jpg",
      "image_url": "/images/uuid.jpg",
      "distance": 0.15
    }
  ],
  "count": 5
}
```

### GET /api/items/list

Получение списка всех товаров.

**Ответ:**
```json
{
  "items": [
    {
      "id": 1,
      "article": "A123",
      "image_path": "/data/images/uuid.jpg",
      "image_url": "/images/uuid.jpg"
    }
  ],
  "total": 10
}
```

## 🗂 Структура проекта

```
TG_BOT_MINI_APP/
├── app/
│   ├── backend/
│   │   ├── main.py              # FastAPI приложение
│   │   ├── models.py            # SQLAlchemy модели
│   │   ├── database.py          # Настройка БД
│   │   ├── embeddings.py        # Генерация эмбеддингов
│   │   └── routers/
│   │       ├── items.py          # Роутер для товаров
│   │       └── search.py         # Роутер для поиска
│   └── bot/
│       ├── bot.py                # Основной файл бота
│       ├── handlers.py           # Обработчики сообщений
│       └── states.py             # FSM состояния
├── data/
│   └── images/                   # Хранилище изображений
├── docker/
│   ├── docker-compose.yml        # Docker Compose конфигурация
│   ├── Dockerfile.backend        # Dockerfile для backend
│   ├── Dockerfile.bot            # Dockerfile для бота
│   ├── Dockerfile.nginx          # Dockerfile для Nginx
│   └── nginx.conf                # Конфигурация Nginx
├── .env.example                  # Пример переменных окружения
├── requirements.txt              # Python зависимости
└── README.md                     # Документация
```

## 🧠 Технологии

### Backend
- **FastAPI** - современный веб-фреймворк
- **SQLAlchemy** - ORM для работы с БД
- **asyncpg** - асинхронный драйвер PostgreSQL
- **pgvector** - расширение PostgreSQL для векторного поиска

### ML
- **OpenCLIP** - модель для генерации эмбеддингов изображений
- **PyTorch** - фреймворк для машинного обучения
- **ViT-L/14** - Vision Transformer модель

### Bot
- **Aiogram 3.x** - асинхронный фреймворк для Telegram ботов

### Infrastructure
- **PostgreSQL 16** - реляционная БД
- **pgvector** - расширение для векторных операций
- **Nginx** - reverse proxy и статические файлы
- **Docker** - контейнеризация

## 🔧 Настройка

### Переменные окружения (.env)

```env
# Telegram Bot Token (обязательно)
BOT_TOKEN=your_telegram_bot_token_here

# Database Configuration
DB_HOST=postgres
DB_PORT=5432
DB_NAME=image_search
DB_USER=postgres
DB_PASSWORD=postgres

# Backend Configuration
BACKEND_URL=http://backend:8000
IMAGES_DIR=/data/images

# Nginx Configuration
NGINX_PORT=80
```

## 📊 База данных

### Структура таблицы items

```sql
CREATE TABLE items (
    id SERIAL PRIMARY KEY,
    article TEXT NOT NULL,
    image_path TEXT NOT NULL,
    embedding VECTOR(768) NOT NULL
);

CREATE INDEX ON items USING ivfflat (embedding vector_cosine_ops);
```

## 🐳 Docker команды

```bash
# Запуск всех сервисов
docker-compose up -d

# Просмотр логов
docker-compose logs -f

# Остановка сервисов
docker-compose down

# Пересборка образов
docker-compose build --no-cache

# Очистка данных (включая БД)
docker-compose down -v
```

## 🔍 Логирование

Все сервисы используют стандартное Python логирование с форматом:
```
%(asctime)s [%(levelname)s] %(name)s: %(message)s
```

Логи можно просмотреть через:
```bash
docker-compose logs -f backend
docker-compose logs -f bot
```

## 🚨 Устранение неполадок

### Бот не отвечает

1. Проверьте, что `BOT_TOKEN` правильно указан в `.env`
2. Проверьте логи: `docker-compose logs bot`
3. Убедитесь, что backend работает: `curl http://localhost/api/health`

### Ошибки при добавлении товара

1. Проверьте, что директория `/data/images` существует и доступна для записи
2. Проверьте логи backend: `docker-compose logs backend`
3. Убедитесь, что модель OpenCLIP загрузилась (первые запуски могут быть долгими)

### Проблемы с базой данных

1. Проверьте, что PostgreSQL запущен: `docker-compose ps postgres`
2. Проверьте логи: `docker-compose logs postgres`
3. Убедитесь, что расширение pgvector установлено

## 📝 Лицензия

Этот проект создан для использования в России с локальными open-source решениями.

## 🤝 Поддержка

При возникновении проблем:
1. Проверьте логи всех сервисов
2. Убедитесь, что все переменные окружения установлены
3. Проверьте, что порты не заняты другими приложениями

## 🔄 Обновление

```bash
# Остановка сервисов
docker-compose down

# Обновление кода
git pull

# Пересборка и запуск
docker-compose build --no-cache
docker-compose up -d
```

