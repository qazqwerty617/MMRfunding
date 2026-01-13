"""
Funding rate monitor
"""
import asyncio
from datetime import datetime
import pytz
from exchanges import (
    BinanceClient, BybitClient, OKXClient, GateClient,
    MEXCClient, KuCoinClient, BingXClient
)
from notification_manager import NotificationManager
from utils.logger import setup_logger
from utils.time_utils import get_minutes_until_funding, should_send_notification
import config


class FundingMonitor:
    """Main funding rate monitor"""
    
    def __init__(self):
        self.logger = setup_logger("FundingMonitor")
        self.notification_manager = NotificationManager()
        
        # Initialize exchange clients
        self.clients = {
            'binance': BinanceClient(),
            'bybit': BybitClient(),
            'okx': OKXClient(),
            'gate': GateClient(),
            'mexc': MEXCClient(),
            'kucoin': KuCoinClient(),
            'bingx': BingXClient()
        }
        
        self.is_running = False
        self.last_funding_hour = None
        self.notification_sent_this_period = False
    
    async def fetch_all_funding_rates(self):
        """Fetch funding rates from all exchanges"""
        tasks = []
        for name, client in self.clients.items():
            tasks.append(self._fetch_exchange_rates(name, client))
        
        results = await asyncio.gather(*tasks)
        
        # Combine all results
        all_rates = {}
        for name, rates in results:
            all_rates[name] = rates
        
        return all_rates
    
    async def _fetch_exchange_rates(self, name, client):
        """Fetch rates from single exchange"""
        try:
            rates = await client.get_funding_rates()
            return (name, rates)
        except Exception as e:
            self.logger.error(f"Error fetching rates from {name}: {str(e)}")
            return (name, {})
    
    def filter_significant_rates(self, all_rates):
        """
        Filter rates that meet threshold criteria
        Returns: list of dicts with exchange, symbol, funding_rate
        """
        alerts = []
        
        for exchange, rates in all_rates.items():
            for symbol, rate in rates.items():
                # Check against thresholds
                if rate >= config.MIN_FUNDING_RATE or rate <= config.MAX_FUNDING_RATE:
                    alerts.append({
                        'exchange': exchange,
                        'symbol': symbol,
                        'funding_rate': rate
                    })
        
        return alerts
    
    async def check_and_notify(self):
        """Main check and notification logic"""
        try:
            minutes_until = get_minutes_until_funding()
            self.logger.info(f"Checking funding rates ({minutes_until} min until funding)")
            
            # Fetch all rates
            all_rates = await self.fetch_all_funding_rates()
            
            # Filter significant rates
            alerts = self.filter_significant_rates(all_rates)
            
            if alerts:
                self.logger.info(f"Found {len(alerts)} significant funding rates")
                
                # Check if we should send notification (5 min before funding)
                if should_send_notification(config.NOTIFICATION_BEFORE_FUNDING):
                    if not self.notification_sent_this_period:
                        self.logger.info("Sending notification (within notification window)")
                        await self.notification_manager.send_notification(alerts)
                        self.notification_sent_this_period = True
                    else:
                        self.logger.info("Notification already sent this period")
                else:
                    self.logger.info(f"Not yet in notification window ({minutes_until} min remaining)")
            else:
                self.logger.info("No significant funding rates found")
            
        except Exception as e:
            self.logger.error(f"Error in check_and_notify: {str(e)}")
    
    def check_funding_period_reset(self):
        """Check if we've entered a new funding period"""
        now = datetime.now(pytz.UTC)
        current_hour = now.hour
        
        # Check if we've passed a funding hour
        if current_hour in config.FUNDING_HOURS:
            if self.last_funding_hour != current_hour:
                self.logger.info(f"New funding period detected (hour {current_hour})")
                self.last_funding_hour = current_hour
                self.notification_sent_this_period = False
                self.notification_manager.clear_sent_notifications()
        else:
            # Reset flag when we're past funding hour
            if self.last_funding_hour == current_hour - 1 or \
               (current_hour == 1 and self.last_funding_hour == 0):
                self.notification_sent_this_period = False
    
    async def run(self):
        """Main monitoring loop"""
        self.logger.info("Starting Funding Rate Monitor")
        self.logger.info(f"Monitoring {len(self.clients)} exchanges")
        self.logger.info(f"Thresholds: >= {config.MIN_FUNDING_RATE}% or <= {config.MAX_FUNDING_RATE}%")
        self.logger.info(f"Notification window: {config.NOTIFICATION_BEFORE_FUNDING} min before funding")
        self.logger.info(f"Check interval: {config.CHECK_INTERVAL} seconds")
        
        # Send startup notification
        await self.notification_manager.send_startup_message(len(self.clients))
        
        self.is_running = True
        
        try:
            while self.is_running:
                # Check for new funding period
                self.check_funding_period_reset()
                
                # Check rates and notify
                await self.check_and_notify()
                
                # Wait before next check
                await asyncio.sleep(config.CHECK_INTERVAL)
                
        except KeyboardInterrupt:
            self.logger.info("Received shutdown signal")
        except Exception as e:
            self.logger.error(f"Fatal error in monitoring loop: {str(e)}")
        finally:
            await self.cleanup()
    
    async def cleanup(self):
        """Clean up resources"""
        self.logger.info("Cleaning up resources...")
        self.is_running = False
        
        # Close all exchange clients
        for name, client in self.clients.items():
            try:
                await client.close_session()
            except Exception as e:
                self.logger.error(f"Error closing {name} client: {str(e)}")
        
        self.logger.info("Cleanup complete")
