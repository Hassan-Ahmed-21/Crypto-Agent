import json
import os
from datetime import datetime, timezone, timedelta

class KBManager:
    def __init__(self, kb_path="data/kb.json"):
        self.kb_path = kb_path
        self.kb = self._load_kb()

    def _load_kb(self):
        if not os.path.exists(self.kb_path):
            return {}
        try:
            with open(self.kb_path, 'r') as f:
                return json.load(f)
        except json.JSONDecodeError:
            return {}

    def save_kb(self):
        os.makedirs(os.path.dirname(self.kb_path), exist_ok=True)
        with open(self.kb_path, 'w') as f:
            json.dump(self.kb, f, indent=4)

    def get_coin(self, symbol):
        """
        Retrieve coin data by symbol.
        Returns None if not found.
        """
        return self.kb.get(symbol.upper())

    def update_coin(self, symbol, data):
        """
        Update or add a coin record.
        merges with existing data if present.
        """
        symbol = symbol.upper()
        if symbol not in self.kb:
            self.kb[symbol] = {}
        
        # update fields
        self.kb[symbol].update(data)
        self.save_kb()

    def is_fresh(self, symbol, ttl_minutes=10):
        """
        Check if the price data for a coin is fresh (within ttl_minutes).
        Returns True if fresh, False if stale or missing timestamp.
        """
        coin_data = self.get_coin(symbol)
        if not coin_data:
            return False
        
        ts_str = coin_data.get("price_timestamp")
        if not ts_str:
            return False
            
        try:
            # Handle ISO format with Z or offset
            if ts_str.endswith('Z'):
                ts_str = ts_str[:-1] + '+00:00'
            
            last_valid = datetime.fromisoformat(ts_str)
            # Ensure last_valid is aware if possible or convert to utc
            if last_valid.tzinfo is None:
                last_valid = last_valid.replace(tzinfo=timezone.utc)
                
            now = datetime.now(timezone.utc)
            delta = now - last_valid
            return delta < timedelta(minutes=ttl_minutes)
        except ValueError:
            return False

if __name__ == "__main__":
    # Simple test
    kb = KBManager(kb_path=r"d:\Agentic AI\Crypto Agent\data\kb.json")
    print("BTC:", kb.get_coin("BTC"))
    print("Fresh?", kb.is_fresh("BTC"))
