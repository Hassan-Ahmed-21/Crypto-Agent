import sys
import os
import unittest
# Add root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.processor import AgentProcessor
# Ensure fresh KB for tests? Or use data/kb.json
# We might want to use a temp KB for testing to avoid polluting the main one, but 
# for this verification, using the main one is fine as long as we reset it or don't care.

class TestCryptoAgent(unittest.TestCase):
    def setUp(self):
        self.agent = AgentProcessor(kb_path="data/kb.json")

    def test_01_btc_kb_hit(self):
        print("\n--- Test 01: BTC KB Hit ---")
        # Ensure BTC is in KB (seeded)
        res = self.agent.process_query("What is the price of BTC?")
        print(res['response'])
        self.assertIn("Bitcoin", res['response'])
        self.assertIn("Source: Knowledge Base", res['response'])

    def test_02_eth_api_hit(self):
        print("\n--- Test 02: ETH API Hit ---")
        # Remove ETH from KB to force API call
        from src.kb_manager import KBManager
        kb = KBManager(kb_path="data/kb.json")
        if "ETH" in kb.kb:
            del kb.kb["ETH"]
            kb.save_kb()
        
        # Re-initialize agent with clean KB
        self.agent = AgentProcessor(kb_path="data/kb.json")
        
        # ETH is not in KB now. Should trigger API.
        res = self.agent.process_query("Tell me about Ethereum")
        print(res['response'])
        self.assertIn("Price:", res['response'])
        self.assertIn("Source: FreeCryptoAPI", res['response'])
        
        # Verify it was cached
        kb_data = self.agent.kb.get_coin("ETH")
        self.assertIsNotNone(kb_data)


    def test_03_context_followup(self):
        print("\n--- Test 03: Context Follow-up ---")
        # Pre-condition: User talks about SOL
        self.agent.process_query("Price of SOL")
        
        # Follow-up
        res = self.agent.process_query("What is its consensus?")
        print(res['response'])
        self.assertIn("Proof of Stake", res['response']) # Mock API returns PoS for SOL
        self.assertIn("SOL", res['response'])

    def test_04_disallowed_query(self):
        print("\n--- Test 04: Disallowed Query ---")
        res = self.agent.process_query("Will Bitcoin go up?")
        print(res['response'])
        self.assertIn("REJECTED", res['response'])
        self.assertIn("not allowed", res['response'])

    def test_05_unknown_coin(self):
        print("\n--- Test 05: Unknown Coin ---")
        res = self.agent.process_query("Price of ZZYZX")
        print(res['response'])
        # Mock API returns None for this
        self.assertIn("REJECTED", res['response'])
        self.assertIn("INSUFFICIENT DATA", res['response'])

if __name__ == '__main__':
    unittest.main()
