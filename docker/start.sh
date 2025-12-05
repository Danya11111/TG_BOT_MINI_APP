#!/bin/bash

# Скрипт для запуска проекта

echo "🚀 Запуск Telegram Bot + Image Similarity Search..."

# Проверка наличия .env файла
if [ ! -f ../.env ]; then
    echo "⚠️  Файл .env не найден. Создаю из .env.example..."
    cp ../.env.example ../.env
    echo "✏️  Пожалуйста, отредактируйте .env и укажите BOT_TOKEN"
    exit 1
fi

# Проверка BOT_TOKEN
if ! grep -q "BOT_TOKEN=.*[^_here]" ../.env; then
    echo "⚠️  BOT_TOKEN не установлен в .env файле"
    echo "✏️  Пожалуйста, отредактируйте .env и укажите ваш Telegram Bot Token"
    exit 1
fi

# Создание директории для изображений
mkdir -p ../data/images

# Запуск Docker Compose
echo "🐳 Запуск Docker контейнеров..."
docker-compose up -d

echo "✅ Проект запущен!"
echo ""
echo "📋 Полезные команды:"
echo "  Просмотр логов: docker-compose logs -f"
echo "  Остановка: docker-compose down"
echo "  Перезапуск: docker-compose restart"
echo ""
echo "🔍 Проверка работы:"
echo "  Backend: curl http://localhost/api/health"
echo "  Nginx: curl http://localhost/"

