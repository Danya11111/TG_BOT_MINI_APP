#!/bin/bash

# Скрипт для автоматического развертывания на сервере

set -e

echo "🚀 Начало развертывания проекта..."

# Проверка наличия Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker не установлен. Установите Docker сначала."
    exit 1
fi

# Проверка наличия Docker Compose
if ! command -v docker compose &> /dev/null; then
    echo "❌ Docker Compose не установлен. Установите Docker Compose сначала."
    exit 1
fi

# Проверка наличия .env файла
if [ ! -f ../.env ]; then
    echo "⚠️  Файл .env не найден. Создаю из .env.example..."
    cp ../.env.example ../.env
    echo "✏️  Пожалуйста, отредактируйте .env и укажите BOT_TOKEN"
    echo "   nano ../.env"
    exit 1
fi

# Проверка BOT_TOKEN
if grep -q "BOT_TOKEN=your_telegram_bot_token_here" ../.env || ! grep -q "BOT_TOKEN=" ../.env; then
    echo "⚠️  BOT_TOKEN не установлен в .env файле"
    echo "✏️  Пожалуйста, отредактируйте .env и укажите ваш Telegram Bot Token"
    echo "   nano ../.env"
    exit 1
fi

# Создание директории для изображений
echo "📁 Создание директорий..."
mkdir -p ../data/images
chmod 755 ../data/images

# Остановка существующих контейнеров (если есть)
echo "🛑 Остановка существующих контейнеров..."
docker compose down 2>/dev/null || true

# Сборка образов
echo "🔨 Сборка Docker образов..."
docker compose build --no-cache

# Запуск контейнеров
echo "🚀 Запуск контейнеров..."
docker compose up -d

# Ожидание готовности сервисов
echo "⏳ Ожидание готовности сервисов..."
sleep 10

# Проверка статуса
echo "📊 Проверка статуса контейнеров..."
docker compose ps

# Проверка health endpoint
echo "🔍 Проверка health endpoint..."
if curl -f http://localhost/api/health > /dev/null 2>&1; then
    echo "✅ Backend работает!"
else
    echo "⚠️  Backend не отвечает. Проверьте логи: docker compose logs backend"
fi

echo ""
echo "✅ Развертывание завершено!"
echo ""
echo "📋 Полезные команды:"
echo "  Просмотр логов: docker compose logs -f"
echo "  Остановка: docker compose down"
echo "  Перезапуск: docker compose restart"
echo ""
echo "🔍 Проверка работы:"
echo "  Backend: curl http://localhost/api/health"
echo "  Логи бота: docker compose logs bot"

