# 🚀 Команды для деплоя

## Часть 1: Загрузка на GitHub

### На вашем компьютере (Windows)

```powershell
# Перейти в директорию проекта
cd C:\Users\qazqwerty\Desktop\MMRfunding

# Инициализировать Git (если еще не сделано)
git init

# Добавить все файлы
git add .

# Создать коммит
git commit -m "Initial commit: Funding Rate Monitor Bot"

# Добавить удаленный репозиторий (замените на ваш URL)
git remote add origin https://github.com/qazqwerty617/MMRfunding.git

# Отправить на GitHub
git push -u origin main
```

**Если `git push` не работает, попробуйте:**

```powershell
git branch -M main
git push -u origin main
```

**Если просит ввести данные GitHub:**

- Username: ваш логин GitHub
- Password: используйте Personal Access Token (не пароль!)

---

## Часть 2: Деплой на сервер

### Подключение к серверу

```bash
# SSH подключение (замените на ваш IP)
ssh root@your-server-ip
```

### Установка на сервере

```bash
# 1. Обновить систему
sudo apt update && sudo apt upgrade -y

# 2. Установить необходимое ПО
sudo apt install python3 python3-pip python3-venv git screen -y

# 3. Клонировать репозиторий
cd ~
git clone https://github.com/qazqwerty617/MMRfunding.git
cd MMRfunding

# 4. Создать виртуальное окружение
python3 -m venv venv

# 5. Активировать виртуальное окружение
source venv/bin/activate

# 6. Установить зависимости
pip install -r requirements.txt

# 7. Настроить .env файл
nano .env
```

**В nano вставьте (Ctrl+Shift+V):**

```env
TELEGRAM_BOT_TOKEN=8317836546:AAFW7GEIb1W5TAaRWpmxikGPMCz5SHjzG2A
TELEGRAM_CHAT_ID=-1003582014728
TELEGRAM_TOPIC_ID=1402
MIN_FUNDING_RATE=1.0
MAX_FUNDING_RATE=-1.0
NOTIFICATION_BEFORE_FUNDING=5
CHECK_INTERVAL=30
```

**Сохранить:** `Ctrl+O` → `Enter` → `Ctrl+X`

### Запуск в screen (24/7)

```bash
# 8. Создать screen сессию
screen -S funding_bot

# 9. Активировать виртуальное окружение
source venv/bin/activate

# 10. Запустить бота
python main.py
```

### Отключиться от screen (бот продолжит работать)

```
Нажмите: Ctrl+A, затем D
```

---

## Управление ботом на сервере

### Вернуться к боту (посмотреть логи)

```bash
screen -r funding_bot
```

### Список всех screen сессий

```bash
screen -ls
```

### Остановить бота

```bash
# Вернуться к сессии
screen -r funding_bot

# Остановить (Ctrl+C)
# Выйти из screen
exit
```

### Перезапустить бота

```bash
# Убить старую сессию
screen -S funding_bot -X quit

# Создать новую
screen -S funding_bot
cd ~/MMRfunding
source venv/bin/activate
python main.py

# Отключиться: Ctrl+A, затем D
```

### Обновить бота (после изменений в Git)

```bash
# Остановить бота
screen -S funding_bot -X quit

# Обновить код
cd ~/MMRfunding
git pull origin main

# Активировать окружение
source venv/bin/activate

# Обновить зависимости (если нужно)
pip install -r requirements.txt --upgrade

# Запустить снова
screen -S funding_bot
source venv/bin/activate
python main.py

# Отключиться: Ctrl+A, затем D
```

### Просмотр логов

```bash
# В реальном времени
tail -f ~/MMRfunding/logs/bot.log

# Последние 100 строк
tail -n 100 ~/MMRfunding/logs/bot.log

# Найти ошибки
grep -i "error" ~/MMRfunding/logs/bot.log
```

---

## Быстрые команды

### Одной командой: запуск бота

```bash
screen -dmS funding_bot bash -c "cd ~/MMRfunding && source venv/bin/activate && python main.py"
```

### Одной командой: перезапуск бота

```bash
screen -S funding_bot -X quit && sleep 2 && screen -dmS funding_bot bash -c "cd ~/MMRfunding && source venv/bin/activate && python main.py"
```

### Проверить работает ли бот

```bash
screen -ls | grep funding_bot
```

Если выводит `funding_bot` - бот работает ✅

---

## Проверка работы

1. **Посмотреть логи:**

   ```bash
   tail -f ~/MMRfunding/logs/bot.log
   ```

2. **Вернуться к screen:**

   ```bash
   screen -r funding_bot
   ```

3. **Проверить Telegram** - должно прийти приветственное сообщение

---

## Важные заметки

- 🔒 **Безопасность:** Файл `.env` содержит токен бота, не делитесь им!
- 🔄 **Автозапуск:** После перезагрузки сервера нужно запустить бота вручную
- 📊 **Логи:** Хранятся в `~/MMRfunding/logs/bot.log`
- ⏰ **Funding периоды:** 00:00, 08:00, 16:00 UTC (03:00, 11:00, 19:00 МСК)

---

## Автозапуск при перезагрузке сервера (Опционально)

Создайте cron job:

```bash
crontab -e
```

Добавьте строку:

```
@reboot sleep 30 && screen -dmS funding_bot bash -c "cd ~/MMRfunding && source venv/bin/activate && python main.py"
```

Сохраните и выйдите.
