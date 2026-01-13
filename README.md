# 🚀 Funding Rate Monitor Bot

Telegram бот для мониторинга funding rate на криптовалютных биржах с автоматическими уведомлениями за 5 минут до окончания funding периода.

## 📋 Описание

Бот отслеживает funding rate на следующих биржах:

- **Binance**
- **Bybit**
- **OKX**
- **Gate.io**
- **MEXC**
- **KuCoin**
- **BingX**

### Критерии уведомлений

Бот отправляет уведомления когда funding rate:

- ≥ **+1.0%** (положительный funding)
- ≤ **-1.0%** (отрицательный funding)

Уведомления приходят **за 5 минут** до окончания funding периода (каждые 8 часов: 00:00, 08:00, 16:00 UTC).

## 🛠️ Установка

### 1. Клонируйте репозиторий или скачайте файлы

```bash
git clone <your-repo-url>
cd MMRfunding
```

### 2. Установите зависимости

```bash
pip install -r requirements.txt
```

### 3. Настройте переменные окружения

Файл `.env` уже создан с вашими данными. Если нужно изменить настройки:

```env
# Telegram Bot Configuration
TELEGRAM_BOT_TOKEN=ваш_токен
TELEGRAM_CHAT_ID=ваш_chat_id
TELEGRAM_TOPIC_ID=ваш_topic_id

# Funding Rate Thresholds (в процентах)
MIN_FUNDING_RATE=1.0
MAX_FUNDING_RATE=-1.0

# Notification Settings (в минутах)
NOTIFICATION_BEFORE_FUNDING=5

# Monitoring Settings (в секундах)
CHECK_INTERVAL=30
```

## 🚀 Запуск

### Локальный запуск

```bash
python main.py
```

### Запуск на сервере (VPS)

#### Через screen

```bash
# Создать новую screen сессию
screen -S funding_bot

# Запустить бота
python main.py

# Отключиться от screen (Ctrl+A, затем D)
```

#### Через nohup

```bash
nohup python main.py > bot.log 2>&1 &
```

#### Проверка работы

```bash
# Просмотр логов
tail -f logs/bot.log

# Вернуться к screen сессии
screen -r funding_bot
```

## 📊 Примеры уведомлений

```
⚠️ FUNDING RATE ALERT ⚠️

🕐 До funding: 4м

BINANCE
🟢 BTCUSDT: +1.234%
🔴 ETHUSDT: -1.456%

BYBIT
🟢 SOLUSDT: +1.100%

━━━━━━━━━━━━━━━━━━━━
📊 Всего: 3 пар
⏰ Проверено в 4м до funding
```

## 📁 Структура проекта

```
MMRfunding/
├── main.py                    # Точка входа
├── config.py                  # Конфигурация
├── funding_monitor.py         # Основная логика мониторинга
├── notification_manager.py    # Telegram уведомления
├── exchanges/                 # Клиенты бирж
│   ├── base_client.py
│   ├── binance_client.py
│   ├── bybit_client.py
│   ├── okx_client.py
│   ├── gate_client.py
│   ├── mexc_client.py
│   ├── kucoin_client.py
│   └── bingx_client.py
├── utils/                     # Утилиты
│   ├── logger.py
│   └── time_utils.py
├── requirements.txt           # Зависимости
├── .env                       # Переменные окружения
└── README.md                  # Документация
```

## ⚙️ Настройки

### Изменение порогов

Отредактируйте файл `.env`:

```env
MIN_FUNDING_RATE=0.5    # Минимальный положительный порог
MAX_FUNDING_RATE=-0.5   # Максимальный отрицательный порог
```

### Изменение времени уведомления

```env
NOTIFICATION_BEFORE_FUNDING=10  # Уведомлять за 10 минут
```

### Изменение частоты проверки

```env
CHECK_INTERVAL=60  # Проверять каждые 60 секунд
```

## 🔧 Устранение неполадок

### Бот не отправляет сообщения

1. Проверьте токен бота в `.env`
2. Убедитесь, что бот добавлен в группу
3. Проверьте правильность chat_id и topic_id

### Ошибки при запуске

```bash
# Переустановите зависимости
pip install -r requirements.txt --upgrade

# Проверьте Python версию (требуется 3.8+)
python --version
```

### Логи не создаются

Убедитесь, что у пользователя есть права на создание папки `logs/` в директории проекта.

## 📝 Логи

Логи сохраняются в `logs/bot.log` с автоматической ротацией (максимум 10MB на файл, 5 резервных копий).

## 🤝 Поддержка

При возникновении проблем проверьте:

1. Логи бота: `logs/bot.log`
2. Правильность конфигурации в `.env`
3. Доступность API бирж

## 📜 Лицензия

MIT License
