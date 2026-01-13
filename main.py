"""
Funding Rate Monitor Bot
Main entry point
"""
import asyncio
from funding_monitor import FundingMonitor
from utils.logger import setup_logger


async def main():
    """Main function"""
    logger = setup_logger("Main")
    logger.info("=" * 50)
    logger.info("FUNDING RATE MONITOR BOT")
    logger.info("=" * 50)
    
    monitor = FundingMonitor()
    
    try:
        await monitor.run()
    except KeyboardInterrupt:
        logger.info("Shutting down...")
    except Exception as e:
        logger.error(f"Fatal error: {str(e)}")
    finally:
        logger.info("Bot stopped")


if __name__ == "__main__":
    asyncio.run(main())
