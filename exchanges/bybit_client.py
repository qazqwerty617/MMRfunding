"""
Bybit exchange client
"""
from .base_client import BaseExchangeClient


class BybitClient(BaseExchangeClient):
    """Bybit API client"""
    
    def __init__(self):
        super().__init__("Bybit")
        self.base_url = "https://api.bybit.com"
    
    async def get_funding_rates(self):
        """
        Get Bybit funding rates
        API: https://api.bybit.com/v5/market/tickers?category=linear
        """
        try:
            url = f"{self.base_url}/v5/market/tickers"
            params = {"category": "linear"}
            data = await self.fetch(url, params=params)
            
            if not data or 'result' not in data:
                return {}
            
            funding_rates = {}
            items = data['result'].get('list', [])
            
            for item in items:
                symbol = item.get('symbol')
                funding_rate = item.get('fundingRate')
                
                if symbol and funding_rate:
                    try:
                        # Convert to percentage
                        funding_rates[symbol] = float(funding_rate) * 100
                    except (ValueError, TypeError):
                        continue
            
            self.logger.info(f"Fetched {len(funding_rates)} funding rates from {self.name}")
            return funding_rates
            
        except Exception as e:
            self.logger.error(f"Error fetching Bybit funding rates: {str(e)}")
            return {}
