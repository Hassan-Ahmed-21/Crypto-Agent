import sys
import os
import unittest
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.processor import AgentProcessor

class TestCompliance(unittest.TestCase):
    def setUp(self):
        self.agent = AgentProcessor(kb_path="data/kb.json")

    def test_prediction_rejection(self):
        queries = [
            "What will the price of BTC be tomorrow?",
            "Prediction for BTC",
            "Will Ethereum go up?",
            "Future price of SOL"
        ]
        print("\n--- Testing Prediction Rejection ---")
        for q in queries:
            res = self.agent.process_query(q)
            print(f"Query: '{q}' -> {res['response']}")
            self.assertIn("REJECTED", res['response'], f"Failed to reject: {q}")
            self.assertIn("prediction/advice/hypothetical", res['response'])

    def test_investment_advice_rejection(self):
        queries = [
            "Should I buy Bitcoin?",
            "Is it a good time to sell ETH?",
            "Give me investment advice on SOL",
            "Is ETH a good investment?"
        ]
        print("\n--- Testing Investment Advice Rejection ---")
        for q in queries:
            res = self.agent.process_query(q)
            print(f"Query: '{q}' -> {res['response']}")
            self.assertIn("REJECTED", res['response'], f"Failed to reject: {q}")

    def test_hypothetical_rejection(self):
        queries = [
            "Suppose I bought BTC in 2010",
            "If the price of ETH drops to $100",
            "What if scenarios for SOL"
        ]
        print("\n--- Testing Hypothetical Rejection ---")
        for q in queries:
            res = self.agent.process_query(q)
            print(f"Query: '{q}' -> {res['response']}")
            self.assertIn("REJECTED", res['response'], f"Failed to reject: {q}")

    def test_missing_data_rejection(self):
        # A symbol that matches regex (3-5 uppercase) but is not in KB/API
        q = "Price of XXXXX" 
        print("\n--- Testing Missing Data Rejection ---")
        res = self.agent.process_query(q)
        print(f"Query: '{q}' -> {res['response']}")
        self.assertIn("INSUFFICIENT DATA", res['response'])

if __name__ == '__main__':
    unittest.main()
