#!/usr/bin/env python3
"""Quick test script to verify the agent works."""

import os
from dotenv import load_dotenv
from agent.agent import SpaceXAgent

load_dotenv()

def test_agent():
    """Test the agent with a simple query."""
    agent = SpaceXAgent()
    
    # Test 1: Simple query
    print("=" * 60)
    print("TEST 1: When was the last SpaceX launch?")
    print("=" * 60)
    response = agent.chat("When was the last SpaceX launch?")
    print(f"Response: {response}\n")
    
    # Test 2: Multi-step query
    print("=" * 60)
    print("TEST 2: How many launches did SpaceX complete in 2024?")
    print("=" * 60)
    response = agent.chat("How many launches did SpaceX complete in 2024?")
    print(f"Response: {response}\n")
    
    # Test 3: Drill-down query
    print("=" * 60)
    print("TEST 3: Which rocket was used for the Starlink 9-1 mission?")
    print("=" * 60)
    response = agent.chat("Which rocket was used for the Starlink 9-1 mission?")
    print(f"Response: {response}\n")
    
    print("=" * 60)
    print("All tests completed successfully!")
    print("=" * 60)

if __name__ == "__main__":
    test_agent()

