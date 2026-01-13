"""
Test script for Funding Rate Monitor
Tests notification sending and exchange connections
"""
import asyncio
from funding_monitor import FundingMonitor
from notification_manager import NotificationManager
from utils.logger import setup_logger


async def test_exchanges():
    """Test all exchange connections"""
    logger = setup_logger("TestExchanges")
    logger.info("Testing exchange connections...")
    
    monitor = FundingMonitor()
    
    # Fetch rates from all exchanges
    all_rates = await monitor.fetch_all_funding_rates()
    
    print("\n" + "="*60)
    print("EXCHANGE CONNECTION TEST RESULTS")
    print("="*60)
    
    for exchange, rates in all_rates.items():
        status = "✅ OK" if rates else "❌ FAILED"
        print(f"{exchange.upper():15} {status:10} ({len(rates)} pairs)")
    
    # Cleanup
    await monitor.cleanup()
    
    print("="*60)


async def test_notification():
    """Test Telegram notification sending"""
    logger = setup_logger("TestNotification")
    logger.info("Testing Telegram notification...")
    
    notification_manager = NotificationManager()
    
    # Create sample alerts
    sample_alerts = [
        {
            'exchange': 'binance',
            'symbol': 'BTCUSDT',
            'funding_rate': 1.234
        },
        {
            'exchange': 'bybit',
            'symbol': 'ETHUSDT',
            'funding_rate': -1.567
        },
        {
            'exchange': 'mexc',
            'symbol': 'SOLUSDT',
            'funding_rate': 1.100
        }
    ]
    
    print("\n" + "="*60)
    print("TELEGRAM NOTIFICATION TEST")
    print("="*60)
    print("Sending test notification with sample data...")
    
    await notification_manager.send_notification(sample_alerts)
    
    print("✅ Test notification sent!")
    print("Check your Telegram group for the message.")
    print("="*60)


async def test_filtering():
    """Test funding rate filtering"""
    logger = setup_logger("TestFiltering")
    logger.info("Testing funding rate filtering...")
    
    monitor = FundingMonitor()
    
    # Fetch real rates
    all_rates = await monitor.fetch_all_funding_rates()
    
    # Filter significant rates
    alerts = monitor.filter_significant_rates(all_rates)
    
    print("\n" + "="*60)
    print("FUNDING RATE FILTERING TEST")
    print("="*60)
    print(f"Total pairs checked: {sum(len(rates) for rates in all_rates.values())}")
    print(f"Significant rates found: {len(alerts)}")
    print("\nFiltered results (≥+1% or ≤-1%):")
    print("-"*60)
    
    # Group by exchange
    by_exchange = {}
    for alert in alerts:
        exchange = alert['exchange']
        if exchange not in by_exchange:
            by_exchange[exchange] = []
        by_exchange[exchange].append(alert)
    
    for exchange, items in sorted(by_exchange.items()):
        print(f"\n{exchange.upper()}:")
        items.sort(key=lambda x: x['funding_rate'], reverse=True)
        for item in items:
            symbol = item['symbol']
            rate = item['funding_rate']
            emoji = "🟢" if rate > 0 else "🔴"
            print(f"  {emoji} {symbol:15} {rate:+7.3f}%")
    
    # Cleanup
    await monitor.cleanup()
    
    print("="*60)


async def main():
    """Main test function"""
    print("\n🧪 FUNDING RATE MONITOR - TEST SUITE 🧪\n")
    
    while True:
        print("\nSelect test to run:")
        print("1. Test exchange connections")
        print("2. Test Telegram notification")
        print("3. Test funding rate filtering")
        print("4. Run all tests")
        print("0. Exit")
        
        choice = input("\nEnter choice (0-4): ").strip()
        
        if choice == "1":
            await test_exchanges()
        elif choice == "2":
            await test_notification()
        elif choice == "3":
            await test_filtering()
        elif choice == "4":
            await test_exchanges()
            await asyncio.sleep(2)
            await test_filtering()
            await asyncio.sleep(2)
            await test_notification()
        elif choice == "0":
            print("\n👋 Exiting...\n")
            break
        else:
            print("❌ Invalid choice, try again")


if __name__ == "__main__":
    asyncio.run(main())
