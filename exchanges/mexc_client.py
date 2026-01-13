"""
MEXC exchange client
"""
from .base_client import BaseExchangeClient


class MEXCClient(BaseExchangeClient):
    """MEXC API client"""
    
    def __init__(self):
        super().__init__("MEXC")
        self.base_url = "https://contract.mexc.com"
    
    async def get_funding_rates(self):
        """
        Get MEXC funding rates
        API: https://contract.mexc.com/api/v1/contract/funding_rate
        """
        try:
            url = f"{self.base_url}/api/v1/contract/funding_rate"
            data = await self.fetch(url)
            
            if not data or 'data' not in data:
                return {}
            
            funding_rates = {}
            for item in data['data']:
                symbol = item.get('symbol')
                funding_rate = item.get('fundingRate')
                
                if symbol and funding_rate:
                    try:
                        funding_rates[symbol] = float(funding_rate) * 100
                    except (ValueError, TypeError):
                        continue
            
            self.logger.info(f"Fetched {len(funding_rates)} funding rates from {self.name}")
            return funding_rates
            
        except Exception as e:
            self.logger.error(f"Error fetching MEXC funding rates: {str(e)}")
            return {}
