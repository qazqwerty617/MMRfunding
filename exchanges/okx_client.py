"""
OKX exchange client
"""
from .base_client import BaseExchangeClient


class OKXClient(BaseExchangeClient):
    """OKX API client"""
    
    def __init__(self):
        super().__init__("OKX")
        self.base_url = "https://www.okx.com"
    
    async def get_funding_rates(self):
        """
        Get OKX funding rates
        API: https://www.okx.com/api/v5/public/funding-rate
        """
        try:
            url = f"{self.base_url}/api/v5/public/funding-rate"
            # OKX requires instId parameter for each contract, so we'll get historical rates
            # Alternative: use /api/v5/public/instruments endpoint first, then query each
            data = await self.fetch(url)
            
            if not data or 'data' not in data:
                return {}
            
            funding_rates = {}
            for item in data['data']:
                inst_id = item.get('instId')  # e.g., BTC-USDT-SWAP
                funding_rate = item.get('fundingRate')
                
                if inst_id and funding_rate:
                    try:
                        # Convert instrument ID to symbol (BTC-USDT-SWAP -> BTCUSDT)
                        symbol = inst_id.replace('-SWAP', '').replace('-', '')
                        funding_rates[symbol] = float(funding_rate) * 100
                    except (ValueError, TypeError):
                        continue
            
            self.logger.info(f"Fetched {len(funding_rates)} funding rates from {self.name}")
            return funding_rates
            
        except Exception as e:
            self.logger.error(f"Error fetching OKX funding rates: {str(e)}")
            return {}
