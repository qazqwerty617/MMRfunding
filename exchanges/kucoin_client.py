"""
KuCoin exchange client
"""
from .base_client import BaseExchangeClient


class KuCoinClient(BaseExchangeClient):
    """KuCoin API client"""
    
    def __init__(self):
        super().__init__("KuCoin")
        self.base_url = "https://api-futures.kucoin.com"
    
    async def get_funding_rates(self):
        """
        Get KuCoin funding rates
        API: https://api-futures.kucoin.com/api/v1/contracts/active
        """
        try:
            url = f"{self.base_url}/api/v1/contracts/active"
            data = await self.fetch(url)
            
            if not data or 'data' not in data:
                return {}
            
            funding_rates = {}
            for item in data['data']:
                symbol = item.get('symbol')  # e.g., XBTUSDTM
                funding_rate = item.get('fundingFeeRate')
                
                if symbol and funding_rate:
                    try:
                        funding_rates[symbol] = float(funding_rate) * 100
                    except (ValueError, TypeError):
                        continue
            
            self.logger.info(f"Fetched {len(funding_rates)} funding rates from {self.name}")
            return funding_rates
            
        except Exception as e:
            self.logger.error(f"Error fetching KuCoin funding rates: {str(e)}")
            return {}
