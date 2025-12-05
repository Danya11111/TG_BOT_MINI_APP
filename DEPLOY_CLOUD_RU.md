# 🚀 Развертывание на Cloud.ru

Краткая инструкция по развертыванию проекта на виртуальной машине Cloud.ru.

## 📋 Быстрый старт

### 1. Подключение к виртуальной машине

В панели Cloud.ru:
- Перейдите в раздел вашей виртуальной машины
- Откройте "Виртуальная консоль" или используйте SSH

### 2. Установка Docker (одна команда)

```bash
# Для Ubuntu 22.04
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER
newgrp docker
```

### 3. Копирование проекта

#### Вариант A: Через виртуальную консоль Cloud.ru

1. На вашем компьютере создайте архив проекта:
   ```powershell
   # В PowerShell на Windows
   Compress-Archive -Path "C:\Users\Daniil Arkhipov\Desktop\TGBOT\TG_BOT_MINI_APP" -DestinationPath "project.zip" -Force
   ```

2. Загрузите архив через виртуальную консоль Cloud.ru (кнопка загрузки файлов)

3. На сервере распакуйте:
   ```bash
   unzip project.zip
   cd TG_BOT_MINI_APP
   ```

#### Вариант B: Через SCP (с вашего компьютера)

```powershell
# В PowerShell на Windows
scp -r "C:\Users\Daniil Arkhipov\Desktop\TGBOT\TG_BOT_MINI_APP" root@your-vm-ip:/root/
```

### 4. Настройка проекта

```bash
cd TG_BOT_MINI_APP

# Создание .env файла
cp .env.example .env

# Редактирование .env
nano .env
```

**Обязательно укажите:**
- `BOT_TOKEN` - ваш токен от @BotFather
- `DB_PASSWORD` - надежный пароль для БД

### 5. Запуск проекта

```bash
cd docker

# Автоматический запуск (использует скрипт)
chmod +x deploy.sh
./deploy.sh

# Или вручную
docker compose up -d
```

### 6. Проверка работы

```bash
# Проверка контейнеров
docker compose ps

# Проверка API
curl http://localhost/api/health

# Просмотр логов
docker compose logs -f
```

## 🌐 Настройка внешнего доступа

### В панели Cloud.ru:

1. Перейдите в "Сетевые параметры" вашей виртуальной машины
2. Найдите "Группа безопасности" или "Firewall"
3. Добавьте правило:
   - **Тип:** Входящий
   - **Протокол:** TCP
   - **Порт:** 80
   - **Источник:** 0.0.0.0/0 (или конкретный IP)

4. Найдите внешний IP адрес вашей виртуальной машины

5. Проверьте доступ:
   ```bash
   curl http://ваш-внешний-ip/api/health
   ```

## 📊 Управление

```bash
# Просмотр логов
docker compose logs -f

# Перезапуск
docker compose restart

# Остановка
docker compose down

# Обновление
docker compose down
git pull  # если используете Git
docker compose build --no-cache
docker compose up -d
```

## 🔐 Безопасность

### Рекомендации:

1. **Измените пароль БД** в `.env` файле
2. **Ограничьте доступ** к порту 80 только с нужных IP
3. **Настройте HTTPS** для продакшена (через Nginx + Let's Encrypt)
4. **Регулярно обновляйте** систему:
   ```bash
   sudo apt-get update && sudo apt-get upgrade -y
   ```

## 🚨 Решение проблем

### Контейнеры не запускаются

```bash
# Проверьте логи
docker compose logs

# Проверьте порты
sudo netstat -tulpn | grep :80
```

### Недостаточно памяти

В Cloud.ru можно увеличить ресурсы виртуальной машины через панель управления.

### Бот не отвечает

```bash
# Проверьте логи бота
docker compose logs bot

# Проверьте токен
docker compose exec bot env | grep BOT_TOKEN
```

## 📞 Полезные ссылки

- Документация Cloud.ru: https://cloud.ru/docs
- Полная инструкция: см. `DEPLOY.md`

