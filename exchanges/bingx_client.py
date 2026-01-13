"""
BingX exchange client
"""
from .base_client import BaseExchangeClient


class BingXClient(BaseExchangeClient):
    """BingX API client"""
    
    def __init__(self):
        super().__init__("BingX")
        self.base_url = "https://open-api.bingx.com"
    
    async def get_funding_rates(self):
        """
        Get BingX funding rates
        API: https://open-api.bingx.com/openApi/swap/v2/quote/premiumIndex
        """
        try:
            url = f"{self.base_url}/openApi/swap/v2/quote/premiumIndex"
            data = await self.fetch(url)
            
            if not data or 'data' not in data:
                return {}
            
            funding_rates = {}
            for item in data['data']:
                symbol = item.get('symbol')
                funding_rate = item.get('lastFundingRate')
                
                if symbol and funding_rate:
                    try:
                        funding_rates[symbol] = float(funding_rate) * 100
                    except (ValueError, TypeError):
                        continue
            
            self.logger.info(f"Fetched {len(funding_rates)} funding rates from {self.name}")
            return funding_rates
            
        except Exception as e:
            self.logger.error(f"Error fetching BingX funding rates: {str(e)}")
            return {}
