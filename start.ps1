# Скрипт запуска Telegram Bot + Image Similarity Search
# Для Windows PowerShell

Write-Host "🚀 Запуск Telegram Bot + Image Similarity Search..." -ForegroundColor Cyan
Write-Host ""

# Проверка наличия Docker
Write-Host "📦 Проверка Docker..." -ForegroundColor Yellow
try {
    $dockerVersion = docker --version 2>&1
    Write-Host "✅ Docker найден: $dockerVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Docker не установлен или не запущен!" -ForegroundColor Red
    Write-Host "   Установите Docker Desktop: https://www.docker.com/products/docker-desktop/" -ForegroundColor Yellow
    Write-Host "   Убедитесь, что Docker Desktop запущен и работает." -ForegroundColor Yellow
    exit 1
}

# Проверка Docker Compose
try {
    $composeVersion = docker compose version 2>&1
    Write-Host "✅ Docker Compose найден: $composeVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Docker Compose не найден!" -ForegroundColor Red
    exit 1
}

# Проверка, что Docker работает
Write-Host ""
Write-Host "🔍 Проверка работы Docker..." -ForegroundColor Yellow
try {
    docker ps > $null 2>&1
    if ($LASTEXITCODE -ne 0) {
        throw "Docker не отвечает"
    }
    Write-Host "✅ Docker работает" -ForegroundColor Green
} catch {
    Write-Host "❌ Docker не запущен или не отвечает!" -ForegroundColor Red
    Write-Host "   Запустите Docker Desktop и подождите, пока он полностью загрузится." -ForegroundColor Yellow
    exit 1
}

# Проверка наличия .env файла
Write-Host ""
Write-Host "📝 Проверка конфигурации..." -ForegroundColor Yellow
if (-not (Test-Path ".env")) {
    Write-Host "⚠️  Файл .env не найден. Создаю из .env.example..." -ForegroundColor Yellow
    if (Test-Path ".env.example") {
        Copy-Item ".env.example" ".env"
        Write-Host "✅ Файл .env создан" -ForegroundColor Green
        Write-Host ""
        Write-Host "⚠️  ВАЖНО: Отредактируйте файл .env и укажите ваш BOT_TOKEN!" -ForegroundColor Red
        Write-Host "   Откройте .env в блокноте и замените 'your_telegram_bot_token_here' на ваш токен" -ForegroundColor Yellow
        Write-Host ""
        $continue = Read-Host "Продолжить запуск? (y/n)"
        if ($continue -ne "y" -and $continue -ne "Y") {
            Write-Host "Запуск отменен." -ForegroundColor Yellow
            exit 0
        }
    } else {
        Write-Host "❌ Файл .env.example не найден!" -ForegroundColor Red
        exit 1
    }
}

# Проверка BOT_TOKEN
$envContent = Get-Content ".env" -Raw
if ($envContent -match "BOT_TOKEN=your_telegram_bot_token_here" -or $envContent -notmatch "BOT_TOKEN=.+") {
    Write-Host "⚠️  BOT_TOKEN не установлен в .env файле!" -ForegroundColor Red
    Write-Host "   Откройте .env и укажите ваш Telegram Bot Token" -ForegroundColor Yellow
    Write-Host ""
    $continue = Read-Host "Продолжить запуск? (y/n)"
    if ($continue -ne "y" -and $continue -ne "Y") {
        Write-Host "Запуск отменен." -ForegroundColor Yellow
        exit 0
    }
} else {
    Write-Host "✅ BOT_TOKEN настроен" -ForegroundColor Green
}

# Создание директории для изображений
Write-Host ""
Write-Host "📁 Проверка директорий..." -ForegroundColor Yellow
if (-not (Test-Path "data\images")) {
    New-Item -ItemType Directory -Path "data\images" -Force | Out-Null
    Write-Host "✅ Директория data\images создана" -ForegroundColor Green
} else {
    Write-Host "✅ Директория data\images существует" -ForegroundColor Green
}

# Переход в директорию docker
Write-Host ""
Write-Host "🐳 Запуск Docker контейнеров..." -ForegroundColor Cyan
Write-Host ""

$dockerDir = "docker"
if (-not (Test-Path $dockerDir)) {
    Write-Host "❌ Директория docker не найдена!" -ForegroundColor Red
    exit 1
}

Push-Location $dockerDir

try {
    # Остановка существующих контейнеров (если есть)
    Write-Host "🛑 Остановка существующих контейнеров (если есть)..." -ForegroundColor Yellow
    docker compose down 2>&1 | Out-Null
    
    # Запуск контейнеров
    Write-Host "🚀 Запуск контейнеров..." -ForegroundColor Cyan
    Write-Host ""
    
    docker compose up -d
    
    if ($LASTEXITCODE -ne 0) {
        Write-Host ""
        Write-Host "❌ Ошибка при запуске контейнеров!" -ForegroundColor Red
        Write-Host "   Проверьте логи: docker compose logs" -ForegroundColor Yellow
        Pop-Location
        exit 1
    }
    
    Write-Host ""
    Write-Host "⏳ Ожидание готовности сервисов (10 секунд)..." -ForegroundColor Yellow
    Start-Sleep -Seconds 10
    
    # Проверка статуса контейнеров
    Write-Host ""
    Write-Host "📊 Статус контейнеров:" -ForegroundColor Cyan
    docker compose ps
    
    Write-Host ""
    Write-Host "🔍 Проверка health endpoint..." -ForegroundColor Yellow
    Start-Sleep -Seconds 3
    
    try {
        $response = Invoke-WebRequest -Uri "http://localhost/api/health" -TimeoutSec 5 -UseBasicParsing -ErrorAction Stop
        if ($response.StatusCode -eq 200) {
            Write-Host "✅ Backend работает! (http://localhost/api/health)" -ForegroundColor Green
        }
    } catch {
        Write-Host "⚠️  Backend еще не готов. Подождите немного и проверьте: http://localhost/api/health" -ForegroundColor Yellow
    }
    
    Write-Host ""
    Write-Host "=" * 60 -ForegroundColor Cyan
    Write-Host "✅ ПРОЕКТ ЗАПУЩЕН!" -ForegroundColor Green
    Write-Host "=" * 60 -ForegroundColor Cyan
    Write-Host ""
    Write-Host "📋 Полезные команды:" -ForegroundColor Yellow
    Write-Host "   Просмотр логов:     docker compose logs -f" -ForegroundColor White
    Write-Host "   Логи backend:       docker compose logs -f backend" -ForegroundColor White
    Write-Host "   Логи бота:          docker compose logs -f bot" -ForegroundColor White
    Write-Host "   Остановка:          docker compose down" -ForegroundColor White
    Write-Host "   Перезапуск:          docker compose restart" -ForegroundColor White
    Write-Host ""
    Write-Host "🔍 Проверка работы:" -ForegroundColor Yellow
    Write-Host "   Backend API:        http://localhost/api/health" -ForegroundColor White
    Write-Host "   Telegram бот:       Найдите @IIIIIIIIImbot в Telegram" -ForegroundColor White
    Write-Host ""
    Write-Host "💡 Первый запуск может занять несколько минут для загрузки модели OpenCLIP" -ForegroundColor Cyan
    Write-Host ""
    
    # Предложение показать логи
    Write-Host "Показать логи? (y/n): " -NoNewline -ForegroundColor Yellow
    $showLogs = Read-Host
    if ($showLogs -eq "y" -or $showLogs -eq "Y") {
        Write-Host ""
        Write-Host "📋 Логи (Ctrl+C для выхода):" -ForegroundColor Cyan
        Write-Host ""
        docker compose logs -f
    }
    
} catch {
    Write-Host ""
    Write-Host "❌ Ошибка: $_" -ForegroundColor Red
    Pop-Location
    exit 1
} finally {
    Pop-Location
}

