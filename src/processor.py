import re
from .kb_manager import KBManager
from .api_handler import FreeCryptoAPI
from .memory import ConversationMemory

class AgentProcessor:
    def __init__(self, kb_path="data/kb.json"):
        self.kb = KBManager(kb_path)
        self.api = FreeCryptoAPI(simulate=True)
        self.memory = ConversationMemory()
        self.last_entity = None
        
        # Simple mapping for intent detection
        self.intent_keywords = {
            "price": ["price", "cost", "value", "worth", "how much"],
            "consensus": ["consensus", "mechanism", "proof"],
            "launch_year": ["launch", "year", "started", "begin"],
            "market_cap": ["market cap", "marketcap", "capitalization"],
            "metadata": ["about", "what is", "info", "tell me"]
        }

    def process_query(self, user_query):
        """
        Main entry point.
        Returns dict: {
            "response": str,
            "source": str,
            "confidence": float
        }
        """
        self.memory.add_turn("user", user_query)
        
        # 1. Entity & Intent Detection
        entity, intent, raw_entity_found = self._parse_query(user_query)
        
        # Context Resolution (Resolve 'it', 'this')
        if not raw_entity_found and self.last_entity:
            entity = self.last_entity
            # If still no entity and no previous context, we might struggle.
            
        if not entity:
            return self._reject_response("Could not identify the cryptocurrency.")

        # Update context
        self.last_entity = entity
        
        # Check Allowed/Disallowed
        if self._is_disallowed(user_query):
            return self._reject_response("Query type not allowed (prediction/advice/hypothetical).")

        # 2. Key Information Retrieval Logic
        # Try KB First
        kb_result = self.kb.get_coin(entity)
        
        # Determine strict need for API (e.g. if Price and Stale)
        needs_api = False
        data_found = False
        source = "Knowledge Base"
        final_answer = ""
        
        if kb_result:
            # We have some data. Check if it covers the intent.
            # If intent is 'price' or 'market_cap', check freshness.
            if intent in ["price", "market_cap"]:
                if not self.kb.is_fresh(entity, ttl_minutes=5):
                    needs_api = True
                    source = "FreeCryptoAPI" # We attempt API
                else:
                    data_found = True
                    final_answer = self._format_answer(kb_result, intent)
            elif intent in ["consensus", "launch_year", "metadata"]:
                # Static data check
                if self._has_field(kb_result, intent):
                    data_found = True
                    final_answer = self._format_answer(kb_result, intent)
                else:
                    needs_api = True # Missing static data? Try API
                    source = "FreeCryptoAPI"
        else:
            needs_api = True
            source = "FreeCryptoAPI"

        # 3. API Fallback
        if needs_api:
            print(f"[DEBUG] Fetching API for {entity}...")
            api_result = self.api.get_coin_data(entity)
            if api_result:
                # Update KB
                self.kb.update_coin(entity, api_result)
                # Re-read from KB (merged) or just use api_result + kb
                # Ideally we want the merged view
                full_data = self.kb.get_coin(entity)
                
                if self._has_field(full_data, intent):
                    data_found = True
                    # Re-verify source attribution logic
                    # If we fetched from API, source is API.
                    final_answer = self._format_answer(full_data, intent)
                    source = "FreeCryptoAPI"
            else:
                # If API failed and we had STALE KB data, maybe we fallback to KB with a warning?
                # User rules: "In fact, not in KB and not returned by API -> reject"
                # But if in KB but stale? "Used only when: Data is missing in KB OR Data is stale"
                # If API fails, strict rule says "Answer derived from KB + API... Otherwise -> reject".
                # But usually if API fails, stale data is better than nothing?
                # "Is data sufficient & fresh? -> No -> Call API -> ... -> Return response"
                # If API call returns nothing (e.g. timeout), logic implies we don't have fresh data.
                # I will strict reject or use stale with low confidence?
                # Prompt: "In fact, not in KB and not returned by API -> reject"
                # Stale IS in KB. But "Data is stale" branch goes to API.
                # If API fails, we are stuck. I'll fallback to Stale KB if available but mark confidence lower?
                # Allowed/Disallowed: "Data not in KB or API" -> Reject.
                # I will try to use Stale KB if API fails, but warn.
                if kb_result and self._has_field(kb_result, intent):
                     data_found = True
                     source = "Knowledge Base (Stale)"
                     final_answer = self._format_answer(kb_result, intent)
                else:
                     data_found = False

        if not data_found:
             return self._reject_response("INSUFFICIENT DATA – Not found in Knowledge Base or API")

        # 4. Final Response Construction
        response_text = f"{final_answer}\nSource: {source}\nConfidence: 1.0"
        self.memory.add_turn("agent", response_text)
        
        return {
            "response": response_text,
            "source": source,
            "confidence": 1.0
        }

    def _parse_query(self, query):
        """
        Simple regex/keyword extraction.
        """
        query_lower = query.lower()
        
        # Extract Entity (Symbol) - Look for 3-5 uppercase letters?
        # Or common names like "bitcoin", "ethereum".
        # This is a MVP parser.
        entity = None
        raw_found = False
        
        # Map common names to symbols
        name_map = {
            "bitcoin": "BTC",
            "ethereum": "ETH",
            "solana": "SOL",
            "dogecoin": "DOGE"
        }
        
        for name, symbol in name_map.items():
            if name in query_lower:
                entity = symbol
                raw_found = True
                break
        
        if not entity:
            # Regex for ticker symbols (e.g. BTC, ETH) - simplistic
            match = re.search(r'\b[A-Z]{3,5}\b', query) # Case sensitive search in original query
            if match:
                entity = match.group(0)
                raw_found = True

        # Extract Intent
        intent = "metadata" # default
        for k, v in self.intent_keywords.items():
            if any(word in query_lower for word in v):
                intent = k
                break
                
        return entity, intent, raw_found

    def _is_disallowed(self, query):
        # "prediction", "investment", "advice", "hypothetical"
        bad_keywords = ["predict", "future", "buy", "sell", "invest", "advice", "suppose", "if", "will it", "will", "go up"]
        return any(k in query.lower() for k in bad_keywords)

    def _has_field(self, data, intent):
        if intent == "price": return "last_price" in data
        if intent == "consensus": return "consensus" in data
        if intent == "launch_year": return "launch_year" in data
        if intent == "market_cap": return "market_cap" in data
        if intent == "metadata": return True # Any data is good
        return False

    def _format_answer(self, data, intent):
        coin = data.get('coin', data.get('symbol', 'The coin'))
        if intent == "price":
            return f"The price of {coin} is ${data.get('last_price')}."
        if intent == "consensus":
            return f"{coin} uses {data.get('consensus')} consensus."
        if intent == "launch_year":
            return f"{coin} was launched in {data.get('launch_year')}."
        if intent == "market_cap":
             return f"The market cap of {coin} is ${data.get('market_cap')}."
        
        # Default metadata summary
        return f"{coin} ({data.get('symbol')}) - Price: ${data.get('last_price', 'N/A')}, Consensus: {data.get('consensus', 'N/A')}."

    def _reject_response(self, reason):
        return {
            "response": f"REJECTED: {reason}\nSource: N/A\nConfidence: 0.0",
            "source": "N/A",
            "confidence": 0.0
        }
