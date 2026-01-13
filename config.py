"""
Configuration module for Funding Rate Monitor Bot
"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Telegram Configuration
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
TELEGRAM_TOPIC_ID = int(os.getenv("TELEGRAM_TOPIC_ID", 0))

# Funding Rate Thresholds (in percentage)
MIN_FUNDING_RATE = float(os.getenv("MIN_FUNDING_RATE", "1.0"))
MAX_FUNDING_RATE = float(os.getenv("MAX_FUNDING_RATE", "-1.0"))

# Notification Settings
NOTIFICATION_BEFORE_FUNDING = int(os.getenv("NOTIFICATION_BEFORE_FUNDING", "5"))  # minutes

# Monitoring Settings
CHECK_INTERVAL = int(os.getenv("CHECK_INTERVAL", "30"))  # seconds

# Exchange List
EXCHANGES = [
    "binance",
    "bybit",
    "okx",
    "gate",
    "mexc",
    "kucoin",
    "bingx"
]

# Funding Intervals (в UTC часах)
FUNDING_HOURS = [0, 8, 16]  # 00:00, 08:00, 16:00 UTC
