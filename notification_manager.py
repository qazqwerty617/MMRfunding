"""
Telegram notification manager
"""
import asyncio
from telegram import Bot
from telegram.error import TelegramError
from utils.logger import setup_logger
from utils.time_utils import format_time_until_funding
import config


class NotificationManager:
    """Manages Telegram notifications"""
    
    def __init__(self):
        self.logger = setup_logger("NotificationManager")
        self.bot = Bot(token=config.TELEGRAM_BOT_TOKEN)
        self.chat_id = config.TELEGRAM_CHAT_ID
        self.topic_id = config.TELEGRAM_TOPIC_ID
        
        # Track sent notifications to avoid spam
        self.sent_notifications = set()
        self.notification_cooldown = {}  # symbol -> timestamp
    
    def _create_notification_key(self, exchange, symbol, funding_rate):
        """Create unique key for tracking sent notifications"""
        # Round funding rate to avoid duplicates for minor changes
        rate_rounded = round(funding_rate, 2)
        return f"{exchange}:{symbol}:{rate_rounded}"
    
    def _format_message(self, alerts):
        """
        Format funding rate alerts into Telegram message
        alerts: list of dicts with keys: exchange, symbol, funding_rate
        """
        if not alerts:
            return None
        
        # Emoji indicators
        positive_emoji = "🟢"  # Long (positive funding)
        negative_emoji = "🔴"  # Short (negative funding)
        
        message = f"⚠️ <b>FUNDING RATE ALERT</b> ⚠️\n\n"
        message += f"🕐 До funding: <b>{format_time_until_funding()}</b>\n\n"
        
        # Group by exchange
        by_exchange = {}
        for alert in alerts:
            exchange = alert['exchange']
            if exchange not in by_exchange:
                by_exchange[exchange] = []
            by_exchange[exchange].append(alert)
        
        # Format each exchange
        for exchange, items in sorted(by_exchange.items()):
            message += f"<b>{exchange.upper()}</b>\n"
            
            # Sort by funding rate (highest first)
            items.sort(key=lambda x: x['funding_rate'], reverse=True)
            
            for item in items:
                symbol = item['symbol']
                rate = item['funding_rate']
                
                # Choose emoji based on rate
                emoji = positive_emoji if rate > 0 else negative_emoji
                
                # Format rate with sign
                rate_str = f"+{rate:.3f}%" if rate > 0 else f"{rate:.3f}%"
                
                message += f"{emoji} {symbol}: <b>{rate_str}</b>\n"
            
            message += "\n"
        
        message += "━━━━━━━━━━━━━━━━━━━━\n"
        message += f"📊 Всего: <b>{len(alerts)}</b> пар\n"
        message += f"⏰ Проверено в {format_time_until_funding()} до funding"
        
        return message
    
    async def send_notification(self, alerts):
        """
        Send notification to Telegram
        alerts: list of dicts with keys: exchange, symbol, funding_rate
        """
        if not alerts:
            return
        
        # Filter out already sent notifications
        new_alerts = []
        for alert in alerts:
            key = self._create_notification_key(
                alert['exchange'],
                alert['symbol'],
                alert['funding_rate']
            )
            
            if key not in self.sent_notifications:
                new_alerts.append(alert)
                self.sent_notifications.add(key)
        
        if not new_alerts:
            self.logger.info("No new alerts to send (all already sent)")
            return
        
        message = self._format_message(new_alerts)
        if not message:
            return
        
        try:
            # Send to topic if specified, otherwise to chat
            if self.topic_id:
                await self.bot.send_message(
                    chat_id=self.chat_id,
                    text=message,
                    parse_mode='HTML',
                    message_thread_id=self.topic_id
                )
            else:
                await self.bot.send_message(
                    chat_id=self.chat_id,
                    text=message,
                    parse_mode='HTML'
                )
            
            self.logger.info(f"Sent notification with {len(new_alerts)} alerts")
            
        except TelegramError as e:
            self.logger.error(f"Failed to send Telegram notification: {str(e)}")
        except Exception as e:
            self.logger.error(f"Unexpected error sending notification: {str(e)}")
    
    async def send_startup_message(self, exchanges_count):
        """Send startup notification"""
        from utils.time_utils import get_next_funding_time, format_time_until_funding
        import config
        
        next_funding = get_next_funding_time()
        next_funding_str = next_funding.strftime("%H:%M UTC")
        
        message = f"✅ <b>FUNDING BOT ЗАПУЩЕН</b> ✅\n\n"
        message += f"🔄 <b>Мониторинг активен</b>\n\n"
        message += f"📊 Отслеживаемые биржи: <b>{exchanges_count}</b>\n"
        message += f"   • Binance\n"
        message += f"   • Bybit\n"
        message += f"   • OKX\n"
        message += f"   • Gate.io\n"
        message += f"   • MEXC\n"
        message += f"   • KuCoin\n"
        message += f"   • BingX\n\n"
        message += f"⚙️ <b>Настройки:</b>\n"
        message += f"   • Порог: ≥+{config.MIN_FUNDING_RATE}% или ≤{config.MAX_FUNDING_RATE}%\n"
        message += f"   • Уведомления: за {config.NOTIFICATION_BEFORE_FUNDING} мин до funding\n"
        message += f"   • Проверка: каждые {config.CHECK_INTERVAL} сек\n\n"
        message += f"🕐 <b>Следующий funding:</b> {next_funding_str}\n"
        message += f"⏰ До funding: <b>{format_time_until_funding()}</b>\n\n"
        message += f"━━━━━━━━━━━━━━━━━━━━\n"
        message += f"🤖 Бот готов к работе!"
        
        try:
            if self.topic_id:
                await self.bot.send_message(
                    chat_id=self.chat_id,
                    text=message,
                    parse_mode='HTML',
                    message_thread_id=self.topic_id
                )
            else:
                await self.bot.send_message(
                    chat_id=self.chat_id,
                    text=message,
                    parse_mode='HTML'
                )
            
            self.logger.info("Sent startup notification")
            
        except TelegramError as e:
            self.logger.error(f"Failed to send startup notification: {str(e)}")
        except Exception as e:
            self.logger.error(f"Unexpected error sending startup notification: {str(e)}")
    
    def clear_sent_notifications(self):
        """Clear sent notifications cache (call after each funding period)"""
        self.sent_notifications.clear()
        self.logger.info("Cleared sent notifications cache")
