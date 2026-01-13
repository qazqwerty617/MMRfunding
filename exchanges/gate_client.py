"""
Gate.io exchange client
"""
from .base_client import BaseExchangeClient


class GateClient(BaseExchangeClient):
    """Gate.io API client"""
    
    def __init__(self):
        super().__init__("Gate")
        self.base_url = "https://api.gateio.ws"
    
    async def get_funding_rates(self):
        """
        Get Gate.io funding rates
        API: https://api.gateio.ws/api/v4/futures/usdt/contracts
        """
        try:
            url = f"{self.base_url}/api/v4/futures/usdt/contracts"
            data = await self.fetch(url)
            
            if not data:
                return {}
            
            funding_rates = {}
            for item in data:
                name = item.get('name')  # e.g., BTC_USDT
                funding_rate = item.get('funding_rate')
                
                if name and funding_rate:
                    try:
                        # Convert name to symbol (BTC_USDT -> BTCUSDT)
                        symbol = name.replace('_', '')
                        funding_rates[symbol] = float(funding_rate) * 100
                    except (ValueError, TypeError):
                        continue
            
            self.logger.info(f"Fetched {len(funding_rates)} funding rates from {self.name}")
            return funding_rates
            
        except Exception as e:
            self.logger.error(f"Error fetching Gate.io funding rates: {str(e)}")
            return {}
