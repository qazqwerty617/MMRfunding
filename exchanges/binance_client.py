"""
Binance exchange client
"""
from .base_client import BaseExchangeClient


class BinanceClient(BaseExchangeClient):
    """Binance Futures API client"""
    
    def __init__(self):
        super().__init__("Binance")
        self.base_url = "https://fapi.binance.com"
    
    async def get_funding_rates(self):
        """
        Get Binance funding rates
        API: https://fapi.binance.com/fapi/v1/premiumIndex
        """
        try:
            url = f"{self.base_url}/fapi/v1/premiumIndex"
            data = await self.fetch(url)
            
            if not data:
                return {}
            
            funding_rates = {}
            for item in data:
                symbol = item.get('symbol')
                funding_rate = float(item.get('lastFundingRate', 0))
                
                if symbol and funding_rate != 0:
                    # Convert to percentage
                    funding_rates[symbol] = funding_rate * 100
            
            self.logger.info(f"Fetched {len(funding_rates)} funding rates from {self.name}")
            return funding_rates
            
        except Exception as e:
            self.logger.error(f"Error fetching Binance funding rates: {str(e)}")
            return {}
