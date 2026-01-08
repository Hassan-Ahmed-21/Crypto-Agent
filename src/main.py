import sys
import os

# Ensure src is in path to allow imports if specific run method used
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.processor import AgentProcessor

def main():
    agent = AgentProcessor(kb_path="data/kb.json")
    print("Crypto Agent Initialized. Type 'exit' to quit.")
    print("--- Supported Commands: 'price of BTC', 'consensus of ETH' ---")
    
    while True:
        try:
            query = input("\nUser: ")
            if not query: continue
            if query.lower() in ["exit", "quit"]:
                break
            
            result = agent.process_query(query)
            print(f"Agent:\n{result['response']}")
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    main()
