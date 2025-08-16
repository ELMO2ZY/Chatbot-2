#!/usr/bin/env python3
"""
Test script for the Dual AI Chatbot
Demonstrates the functionality of both regex pattern matching and TF-IDF similarity matching
"""

import requests
import json
import time

def test_chatbot():
    """Test the chatbot with various types of messages"""
    
    base_url = "http://localhost:5000"
    
    # Test messages for different AI approaches
    test_messages = [
        # Regex Pattern Matching Tests
        ("Hello!", "Regex greeting test"),
        ("Hi there!", "Regex greeting test"),
        ("Goodbye!", "Regex farewell test"),
        ("Thank you!", "Regex gratitude test"),
        ("Yes, that's correct", "Regex affirmation test"),
        ("No, I don't think so", "Regex negation test"),
        ("Help me please", "Regex help test"),
        
        # TF-IDF Similarity Matching Tests
        ("What is Python programming?", "TF-IDF technology test"),
        ("Explain machine learning", "TF-IDF AI test"),
        ("Tell me about web development", "TF-IDF programming test"),
        ("What is data science?", "TF-IDF data science test"),
        ("How does cloud computing work?", "TF-IDF technology test"),
        ("Explain artificial intelligence", "TF-IDF AI test"),
        
        # Edge Cases
        ("Random gibberish message", "Edge case test"),
        ("", "Empty message test"),
    ]
    
    print("🤖 Dual AI Chatbot Test Suite")
    print("=" * 50)
    
    # Test health endpoint
    print("\n1. Testing Health Endpoint...")
    try:
        response = requests.get(f"{base_url}/health")
        if response.status_code == 200:
            health_data = response.json()
            print(f"✅ Health check passed: {health_data['status']}")
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server. Make sure the Flask app is running.")
        return
    
    # Test knowledge base endpoint
    print("\n2. Testing Knowledge Base Endpoint...")
    try:
        response = requests.get(f"{base_url}/api/knowledge")
        if response.status_code == 200:
            kb_data = response.json()
            print(f"✅ Knowledge base info: {kb_data['total_responses']} responses across {len(kb_data['categories'])} categories")
        else:
            print(f"❌ Knowledge base check failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Knowledge base check error: {e}")
    
    # Test chat messages
    print("\n3. Testing Chat Messages...")
    print("-" * 50)
    
    for message, description in test_messages:
        print(f"\n📝 Test: {description}")
        print(f"Message: '{message}'")
        
        try:
            start_time = time.time()
            response = requests.post(
                f"{base_url}/chat",
                json={"message": message},
                headers={"Content-Type": "application/json"}
            )
            end_time = time.time()
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ Response: {data['response']}")
                print(f"   Method: {data['method'].upper()}")
                print(f"   Intent: {data['intent']}")
                print(f"   Response Time: {data['response_time']}ms")
                print(f"   Total Time: {(end_time - start_time) * 1000:.2f}ms")
            else:
                print(f"❌ Error: {response.status_code} - {response.text}")
                
        except requests.exceptions.RequestException as e:
            print(f"❌ Request failed: {e}")
        
        time.sleep(0.5)  # Small delay between requests
    
    print("\n" + "=" * 50)
    print("🎉 Test suite completed!")
    print("\nTo run the chatbot in your browser:")
    print("1. Make sure the Flask app is running: python app.py")
    print("2. Open http://localhost:5000 in your browser")
    print("3. Start chatting with the dual AI chatbot!")

if __name__ == "__main__":
    test_chatbot()
