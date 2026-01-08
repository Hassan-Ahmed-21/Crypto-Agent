import requests
import random
from datetime import datetime, timezone

class FreeCryptoAPI:
    BASE_URL = "https://freecryptoapi.com/api"
    
    def __init__(self, simulate=True):
        self.simulate = simulate

    def get_coin_data(self, symbol):
        """
        Fetches data for a coin.
        Returns a dict with keys: price, market_cap, timestamp, etc.
        Returns None if failed.
        """
        symbol = symbol.upper()
        
        if self.simulate:
            return self._msg_simulate(symbol)

        try:
            # Hypothetical endpoint
            url = f"{self.BASE_URL}/v1/getData"
            params = {"symbol": symbol}
            response = requests.get(url, params=params, timeout=5)
            response.raise_for_status()
            data = response.json()
            # Transform to our schema
            return {
                "last_price": data.get("price"),
                "price_timestamp": datetime.now(timezone.utc).isoformat()
            }
        except requests.RequestException:
            # Fallback or just return None
            return None

    def _msg_simulate(self, symbol):
        """
        Simulate API response for testing.
        """
        # Hardcoded simulation for a few coins
        prices = {
            "ETH": 3500.00,
            "SOL": 145.50,
            "DOGE": 0.12,
            "BTC": 45000.00 # Simulated diff from KB
        }
        
        if symbol in prices:
            price = prices[symbol]
            # Add some random variance
            price += random.uniform(-10, 10)
            return {
                "coin": symbol, # Mock name as symbol for now or map it
                "symbol": symbol,
                "last_price": round(price, 2),
                "price_timestamp": datetime.now(timezone.utc).isoformat(),
                "market_cap": price * 1_000_000, # Mock
                "consensus": "Proof of Stake" if symbol != "BTC" else "Proof of Work" # Mock static data that might come from API
            }
        return None

if __name__ == "__main__":
    api = FreeCryptoAPI(simulate=True)
    print(api.get_coin_data("ETH"))
