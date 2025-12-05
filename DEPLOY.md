# 🚀 Развертывание на виртуальной машине

Инструкция по развертыванию проекта на виртуальной машине Cloud.ru или любой другой Linux-машине.

## 📋 Предварительные требования

- Виртуальная машина с Ubuntu 22.04 (или другой Linux дистрибутив)
- Доступ по SSH
- Минимум 4GB RAM
- 10GB свободного места на диске

## 🔧 Шаг 1: Подключение к виртуальной машине

```bash
# Подключитесь к вашей виртуальной машине через SSH
ssh username@your-vm-ip
```

Или используйте виртуальную консоль в панели Cloud.ru.

## 📦 Шаг 2: Установка Docker и Docker Compose

### Для Ubuntu/Debian:

```bash
# Обновление пакетов
sudo apt-get update

# Установка зависимостей
sudo apt-get install -y \
    ca-certificates \
    curl \
    gnupg \
    lsb-release

# Добавление официального GPG ключа Docker
sudo mkdir -p /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg

# Настройка репозитория
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Установка Docker
sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# Проверка установки
docker --version
docker compose version

# Добавление текущего пользователя в группу docker (чтобы не использовать sudo)
sudo usermod -aG docker $USER
newgrp docker
```

## 📥 Шаг 3: Копирование проекта на сервер

### Вариант 1: Через Git (если проект в репозитории)

```bash
# Установка Git (если не установлен)
sudo apt-get install -y git

# Клонирование проекта
git clone <your-repository-url>
cd TG_BOT_MINI_APP
```

### Вариант 2: Через SCP (с локального компьютера)

На вашем локальном компьютере (Windows PowerShell):

```powershell
# Создание архива проекта (исключая ненужные файлы)
# Или просто скопируйте папку проекта

# Копирование через SCP
scp -r "C:\Users\Daniil Arkhipov\Desktop\TGBOT\TG_BOT_MINI_APP" username@your-vm-ip:/home/username/
```

### Вариант 3: Через виртуальную консоль Cloud.ru

1. Загрузите проект на ваш компьютер в виде архива
2. Загрузите архив через виртуальную консоль Cloud.ru
3. Распакуйте на сервере:

```bash
unzip TG_BOT_MINI_APP.zip
cd TG_BOT_MINI_APP
```

## ⚙️ Шаг 4: Настройка проекта

```bash
# Переход в директорию проекта
cd TG_BOT_MINI_APP

# Создание файла .env из примера
cp .env.example .env

# Редактирование .env файла
nano .env
```

В файле `.env` укажите:

```env
# Telegram Bot Token (обязательно!)
BOT_TOKEN=ваш_токен_от_BotFather

# Database Configuration
DB_HOST=postgres
DB_PORT=5432
DB_NAME=image_search
DB_USER=postgres
DB_PASSWORD=postgres  # Рекомендуется изменить на более безопасный пароль!

# Backend Configuration
BACKEND_URL=http://backend:8000
IMAGES_DIR=/data/images

# Nginx Configuration
NGINX_PORT=80
```

**Важно:** Измените `DB_PASSWORD` на надежный пароль!

## 🐳 Шаг 5: Запуск проекта

```bash
# Переход в директорию docker
cd docker

# Запуск всех сервисов
docker compose up -d

# Просмотр логов (для проверки)
docker compose logs -f
```

## 🔍 Шаг 6: Проверка работы

```bash
# Проверка статуса контейнеров
docker compose ps

# Проверка health endpoint
curl http://localhost/api/health

# Просмотр логов конкретного сервиса
docker compose logs backend
docker compose logs bot
docker compose logs postgres
```

## 🌐 Шаг 7: Настройка доступа извне

### Настройка Firewall (если используется)

```bash
# Разрешение HTTP трафика
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp  # Если будете использовать HTTPS

# Проверка статуса firewall
sudo ufw status
```

### Настройка в Cloud.ru

1. Перейдите в раздел "Сетевые параметры" вашей виртуальной машины
2. Убедитесь, что группа безопасности разрешает входящий трафик на порт 80
3. Если нужно, добавьте правило:
   - Протокол: TCP
   - Порт: 80
   - Источник: 0.0.0.0/0 (или конкретный IP)

### Получение внешнего IP

В панели Cloud.ru найдите внешний IP адрес вашей виртуальной машины. Теперь вы можете:

- Доступ к API: `http://your-vm-ip/api/health`
- Доступ к изображениям: `http://your-vm-ip/images/...`

## 🔐 Шаг 8: Настройка HTTPS (опционально, но рекомендуется)

Для продакшена рекомендуется настроить HTTPS через Nginx и Let's Encrypt:

```bash
# Установка Certbot
sudo apt-get install -y certbot python3-certbot-nginx

# Получение сертификата (замените your-domain.com на ваш домен)
sudo certbot --nginx -d your-domain.com
```

## 📊 Мониторинг и управление

### Полезные команды:

```bash
# Просмотр логов всех сервисов
docker compose logs -f

# Просмотр логов конкретного сервиса
docker compose logs -f backend
docker compose logs -f bot

# Перезапуск сервиса
docker compose restart backend
docker compose restart bot

# Остановка всех сервисов
docker compose down

# Остановка с удалением данных (ОСТОРОЖНО!)
docker compose down -v

# Пересборка образов
docker compose build --no-cache
docker compose up -d
```

### Проверка использования ресурсов:

```bash
# Использование диска
df -h

# Использование памяти и CPU
docker stats

# Логи системы
journalctl -u docker
```

## 🔄 Обновление проекта

```bash
# Остановка сервисов
cd docker
docker compose down

# Обновление кода (если через Git)
cd ..
git pull

# Пересборка и запуск
cd docker
docker compose build --no-cache
docker compose up -d
```

## 🚨 Устранение проблем

### Проблема: Контейнеры не запускаются

```bash
# Проверьте логи
docker compose logs

# Проверьте, не заняты ли порты
sudo netstat -tulpn | grep :80
sudo netstat -tulpn | grep :5432
```

### Проблема: Бот не отвечает

```bash
# Проверьте логи бота
docker compose logs bot

# Убедитесь, что BOT_TOKEN правильно указан
docker compose exec bot env | grep BOT_TOKEN
```

### Проблема: База данных не подключается

```bash
# Проверьте логи PostgreSQL
docker compose logs postgres

# Проверьте подключение к БД
docker compose exec postgres psql -U postgres -d image_search -c "SELECT 1;"
```

### Проблема: Недостаточно памяти

```bash
# Проверьте использование памяти
free -h
docker stats

# Если нужно, увеличьте swap
sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
```

## 📝 Автозапуск при перезагрузке сервера

Docker Compose по умолчанию не запускает контейнеры при перезагрузке. Для автозапуска:

```bash
# Создание systemd сервиса
sudo nano /etc/systemd/system/image-search.service
```

Добавьте:

```ini
[Unit]
Description=Image Search Bot Service
Requires=docker.service
After=docker.service

[Service]
Type=oneshot
RemainAfterExit=yes
WorkingDirectory=/home/username/TG_BOT_MINI_APP/docker
ExecStart=/usr/bin/docker compose up -d
ExecStop=/usr/bin/docker compose down
TimeoutStartSec=0

[Install]
WantedBy=multi-user.target
```

Активация:

```bash
sudo systemctl daemon-reload
sudo systemctl enable image-search.service
sudo systemctl start image-search.service
```

## ✅ Проверочный список

- [ ] Docker и Docker Compose установлены
- [ ] Проект скопирован на сервер
- [ ] Файл `.env` создан и настроен
- [ ] `BOT_TOKEN` указан в `.env`
- [ ] Все контейнеры запущены (`docker compose ps`)
- [ ] Backend отвечает (`curl http://localhost/api/health`)
- [ ] Бот работает (проверка в Telegram)
- [ ] Firewall настроен (если используется)
- [ ] Внешний доступ работает (если нужен)

## 📞 Дополнительная помощь

Если возникли проблемы:
1. Проверьте логи: `docker compose logs -f`
2. Убедитесь, что все переменные окружения установлены
3. Проверьте, что порты не заняты другими приложениями
4. Убедитесь, что у виртуальной машины достаточно ресурсов

