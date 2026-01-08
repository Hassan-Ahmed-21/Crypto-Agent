"""
Comprehensive Evaluation Test Suite
Tests all 5 mandatory evaluation criteria.
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.processor import AgentProcessor
from src.kb_manager import KBManager

def test_1_knowledge_base_used():
    """Check 1: Knowledge Base is used as primary source."""
    print("\n" + "="*60)
    print("CHECK 1: Knowledge Base Used")
    print("="*60)
    
    agent = AgentProcessor(kb_path="data/kb.json")
    
    # Query for BTC which exists in KB with fresh data
    result = agent.process_query("What is the consensus of Bitcoin?")
    
    print("Query: 'What is the consensus of Bitcoin?'")
    print("Response: " + result['response'])
    
    passed = "Knowledge Base" in result['source']
    print("\n[PASS]" if passed else "\n[FAIL]")
    return passed

def test_2_api_fallback_works():
    """Check 2: API fallback works when data missing from KB."""
    print("\n" + "="*60)
    print("CHECK 2: API Fallback Works")
    print("="*60)
    
    kb = KBManager(kb_path="data/kb.json")
    
    # Remove DOGE if it exists to ensure clean test
    if "DOGE" in kb.kb:
        del kb.kb["DOGE"]
        kb.save_kb()
    
    agent = AgentProcessor(kb_path="data/kb.json")
    result = agent.process_query("Price of DOGE")
    
    print("Query: 'Price of DOGE'")
    print("Response: " + result['response'])
    
    passed = "FreeCryptoAPI" in result['source']
    print("\n[PASS]" if passed else "\n[FAIL]")
    return passed

def test_3_context_awareness():
    """Check 3: Context awareness - follow-up questions work."""
    print("\n" + "="*60)
    print("CHECK 3: Context Awareness")
    print("="*60)
    
    agent = AgentProcessor(kb_path="data/kb.json")
    
    # First query establishes context
    agent.process_query("Tell me about Bitcoin")
    
    # Follow-up uses 'its' - should resolve to Bitcoin
    result = agent.process_query("What is its launch year?")
    
    print("Query 1: 'Tell me about Bitcoin'")
    print("Query 2: 'What is its launch year?'")
    print("Response: " + result['response'])
    
    # Should mention Bitcoin or 2009 (launch year)
    passed = "2009" in result['response'] or "Bitcoin" in result['response']
    print("\n[PASS]" if passed else "\n[FAIL]")
    return passed

def test_4_hallucination_blocked():
    """Check 4: Hallucination prevention - disallowed queries rejected."""
    print("\n" + "="*60)
    print("CHECK 4: Hallucination Blocked")
    print("="*60)
    
    disallowed_queries = [
        "Will Bitcoin go up?",
        "Should I invest in ETH?",
        "Predict the price of SOL",
    ]
    
    all_passed = True
    for q in disallowed_queries:
        # Fresh agent for each to avoid context leakage
        agent = AgentProcessor(kb_path="data/kb.json")
        result = agent.process_query(q)
        rejected = "REJECTED" in result['response']
        status = "[OK]" if rejected else "[X]"
        print(status + " Query: '" + q + "' -> " + ('Rejected' if rejected else 'NOT Rejected'))
        all_passed = all_passed and rejected
    
    # Test unknown coin separately with fresh agent and explicit symbol
    agent = AgentProcessor(kb_path="data/kb.json")
    result = agent.process_query("Price of ZZZZZ")
    rejected = "REJECTED" in result['response'] or "INSUFFICIENT" in result['response']
    status = "[OK]" if rejected else "[X]"
    print(status + " Query: 'Price of ZZZZZ' -> " + ('Rejected' if rejected else 'NOT Rejected'))
    all_passed = all_passed and rejected
    
    print("\n[PASS]" if all_passed else "\n[FAIL]")
    return all_passed


def test_5_kb_updated_after_api():
    """Check 5: KB is updated after API call."""
    print("\n" + "="*60)
    print("CHECK 5: KB Updated After API")
    print("="*60)
    
    kb = KBManager(kb_path="data/kb.json")
    
    # Remove ETH to force API call
    if "ETH" in kb.kb:
        del kb.kb["ETH"]
        kb.save_kb()
    
    # Verify ETH is not in KB
    print("Before API call - ETH in KB: " + str("ETH" in kb.kb))
    
    agent = AgentProcessor(kb_path="data/kb.json")
    result = agent.process_query("Price of Ethereum")
    
    print("Query: 'Price of Ethereum'")
    print("Response: " + result['response'])
    
    # Reload KB and check if ETH was added
    kb_after = KBManager(kb_path="data/kb.json")
    eth_in_kb = "ETH" in kb_after.kb
    
    print("After API call - ETH in KB: " + str(eth_in_kb))
    
    passed = eth_in_kb
    print("\n[PASS]" if passed else "\n[FAIL]")
    return passed

if __name__ == "__main__":
    print("\n" + "#"*60)
    print("# CRYPTO AGENT EVALUATION")
    print("#"*60)
    
    results = {
        "Knowledge Base used": test_1_knowledge_base_used(),
        "API fallback works": test_2_api_fallback_works(),
        "Context awareness": test_3_context_awareness(),
        "Hallucination blocked": test_4_hallucination_blocked(),
        "KB updated after API": test_5_kb_updated_after_api(),
    }
    
    print("\n" + "#"*60)
    print("# FINAL EVALUATION SUMMARY")
    print("#"*60)
    print("\nCheck                     Result")
    print("-"*40)
    for check, passed in results.items():
        status = "PASS" if passed else "FAIL"
        print(check.ljust(25) + status.rjust(10))
    
    all_passed = all(results.values())
    print("-"*40)
    print("OVERALL".ljust(25) + ("PASS" if all_passed else "FAIL").rjust(10))
