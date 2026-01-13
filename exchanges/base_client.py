"""
Base exchange client class
"""
import aiohttp
import asyncio
from abc import ABC, abstractmethod
from utils.logger import setup_logger


class BaseExchangeClient(ABC):
    """Base class for all exchange clients"""
    
    def __init__(self, name):
        self.name = name
        self.logger = setup_logger(f"{name}Client")
        self.session = None
    
    async def init_session(self):
        """Initialize aiohttp session"""
        if self.session is None:
            self.session = aiohttp.ClientSession()
    
    async def close_session(self):
        """Close aiohttp session"""
        if self.session:
            await self.session.close()
            self.session = None
    
    async def fetch(self, url, params=None, headers=None, max_retries=3):
        """
        Fetch data from URL with retry logic
        """
        await self.init_session()
        
        for attempt in range(max_retries):
            try:
                async with self.session.get(url, params=params, headers=headers, timeout=10) as response:
                    if response.status == 200:
                        return await response.json()
                    else:
                        self.logger.warning(f"{self.name} returned status {response.status}")
            except asyncio.TimeoutError:
                self.logger.warning(f"{self.name} request timeout (attempt {attempt + 1}/{max_retries})")
            except Exception as e:
                self.logger.error(f"{self.name} error: {str(e)}")
            
            if attempt < max_retries - 1:
                await asyncio.sleep(1 * (attempt + 1))  # Exponential backoff
        
        return None
    
    @abstractmethod
    async def get_funding_rates(self):
        """
        Get current funding rates
        Returns: dict {symbol: funding_rate}
        """
        pass
    
    def filter_by_threshold(self, funding_rates, min_threshold=1.0, max_threshold=-1.0):
        """
        Filter funding rates by threshold
        min_threshold: minimum positive rate (e.g., 1.0 for 1%)
        max_threshold: maximum negative rate (e.g., -1.0 for -1%)
        Returns: dict of filtered rates
        """
        filtered = {}
        for symbol, rate in funding_rates.items():
            # Convert to percentage if needed
            rate_percent = rate * 100 if abs(rate) < 1 else rate
            
            # Check if rate meets threshold
            if rate_percent >= min_threshold or rate_percent <= max_threshold:
                filtered[symbol] = rate_percent
        
        return filtered
