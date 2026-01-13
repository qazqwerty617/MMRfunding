# 🚀 Деплой на VPS/Сервер

## Пошаговая инструкция

### 1. Подготовка сервера

```bash
# Обновить систему
sudo apt update && sudo apt upgrade -y

# Установить Python 3.8+
sudo apt install python3 python3-pip python3-venv -y

# Установить Git
sudo apt install git -y

# Установить screen (для запуска в фоне)
sudo apt install screen -y
```

### 2. Клонирование проекта

```bash
# Перейти в домашнюю директорию
cd ~

# Клонировать репозиторий (если используете Git)
git clone <your-repo-url> MMRfunding

# Или загрузить файлы через SFTP/SCP
```

### 3. Настройка окружения

```bash
# Перейти в директорию проекта
cd MMRfunding

# Создать виртуальное окружение
python3 -m venv venv

# Активировать виртуальное окружение
source venv/bin/activate

# Установить зависимости
pip install -r requirements.txt
```

### 4. Конфигурация

```bash
# Скопировать пример конфигурации
cp .env.example .env

# Отредактировать .env
nano .env
```

Вставьте ваши данные:

```env
TELEGRAM_BOT_TOKEN=8317836546:AAFW7GEIb1W5TAaRWpmxikGPMCz5SHjzG2A
TELEGRAM_CHAT_ID=-1003582014728
TELEGRAM_TOPIC_ID=1402

MIN_FUNDING_RATE=1.0
MAX_FUNDING_RATE=-1.0
NOTIFICATION_BEFORE_FUNDING=5
CHECK_INTERVAL=30
```

Сохраните: `Ctrl+O`, `Enter`, `Ctrl+X`

### 5. Тестирование

```bash
# Активировать виртуальное окружение (если не активно)
source venv/bin/activate

# Запустить тестовый скрипт
python test_bot.py

# Выберите опцию 2 для тестовой отправки в Telegram
# Проверьте, что сообщение пришло
```

### 6. Запуск в production

#### Вариант A: Через screen (рекомендуется)

```bash
# Создать новую screen сессию
screen -S funding_bot

# Активировать виртуальное окружение
source venv/bin/activate

# Запустить бота
python main.py

# Отключиться от screen (бот продолжит работать)
# Нажмите: Ctrl+A, затем D
```

**Управление screen:**

```bash
# Список всех screen сессий
screen -ls

# Вернуться к сессии
screen -r funding_bot

# Убить сессию (остановить бота)
screen -S funding_bot -X quit
```

#### Вариант B: Через systemd (для продвинутых)

Создайте файл сервиса:

```bash
sudo nano /etc/systemd/system/funding-bot.service
```

Содержимое:

```ini
[Unit]
Description=Funding Rate Monitor Bot
After=network.target

[Service]
Type=simple
User=your_username
WorkingDirectory=/home/your_username/MMRfunding
Environment="PATH=/home/your_username/MMRfunding/venv/bin"
ExecStart=/home/your_username/MMRfunding/venv/bin/python main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Замените `your_username` на ваше имя пользователя.

Активация:

```bash
# Перезагрузить systemd
sudo systemctl daemon-reload

# Запустить бота
sudo systemctl start funding-bot

# Включить автозапуск
sudo systemctl enable funding-bot

# Проверить статус
sudo systemctl status funding-bot

# Просмотр логов
sudo journalctl -u funding-bot -f
```

#### Вариант C: Через nohup

```bash
# Активировать виртуальное окружение
source venv/bin/activate

# Запустить в фоне
nohup python main.py > bot.log 2>&1 &

# Сохранить PID
echo $! > bot.pid

# Остановить бота
kill $(cat bot.pid)
```

### 7. Мониторинг

#### Просмотр логов

```bash
# Логи приложения
tail -f logs/bot.log

# Логи в реальном времени с фильтром
tail -f logs/bot.log | grep "ALERT"

# Последние 50 строк
tail -n 50 logs/bot.log
```

#### Проверка работы

```bash
# Вернуться к screen сессии
screen -r funding_bot

# Проверить процесс
ps aux | grep python | grep main.py

# Проверить использование ресурсов
htop
```

### 8. Обновление бота

```bash
# Остановить бота
screen -S funding_bot -X quit

# Перейти в директорию
cd ~/MMRfunding

# Получить обновления (если используете Git)
git pull origin main

# Активировать виртуальное окружение
source venv/bin/activate

# Обновить зависимости
pip install -r requirements.txt --upgrade

# Запустить снова
screen -S funding_bot
source venv/bin/activate
python main.py
```

### 9. Автоматический перезапуск при падении

Создайте скрипт наблюдателя:

```bash
nano watch_bot.sh
```

Содержимое:

```bash
#!/bin/bash

while true; do
    if ! screen -list | grep -q "funding_bot"; then
        echo "Bot is down, restarting..."
        cd ~/MMRfunding
        screen -dmS funding_bot bash -c "source venv/bin/activate && python main.py"
    fi
    sleep 60
done
```

Сделать исполняемым и запустить:

```bash
chmod +x watch_bot.sh
screen -dmS bot_watcher ./watch_bot.sh
```

### 10. Безопасность

```bash
# Ограничить доступ к .env
chmod 600 .env

# Добавить .env в .gitignore (если используете Git)
echo ".env" >> .gitignore

# Настроить firewall (опционально)
sudo ufw allow ssh
sudo ufw allow https
sudo ufw enable
```

## Устранение неполадок на сервере

### Бот не запускается

```bash
# Проверить Python версию
python3 --version

# Проверить установку зависимостей
pip list

# Переустановить зависимости
pip install -r requirements.txt --force-reinstall
```

### Ошибки в логах

```bash
# Посмотреть полный лог
cat logs/bot.log

# Найти ошибки
grep -i "error" logs/bot.log
grep -i "exception" logs/bot.log
```

### Проблемы с сетью

```bash
# Проверить доступ к API бирж
curl https://fapi.binance.com/fapi/v1/ping

# Проверить DNS
ping api.binance.com
```

## Команды для быстрого старта

```bash
# Полная установка одной командой
cd ~ && \
git clone <your-repo> MMRfunding && \
cd MMRfunding && \
python3 -m venv venv && \
source venv/bin/activate && \
pip install -r requirements.txt && \
cp .env.example .env && \
echo "✅ Setup complete! Edit .env and run: python main.py"
```

## Резервное копирование

```bash
# Создать бэкап конфигурации
tar -czf funding_bot_backup_$(date +%Y%m%d).tar.gz .env logs/

# Восстановить из бэкапа
tar -xzf funding_bot_backup_YYYYMMDD.tar.gz
```
