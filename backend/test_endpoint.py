#!/usr/bin/env python3
"""
Test script for the FastAPI backend endpoint.
This script tests the /generate-code endpoint with a sample question.
"""

import requests
import json

def test_generate_code_endpoint():
    """Test the generate-code endpoint with a sample question"""
    
    # API endpoint URL
    url = "http://localhost:8000/chat"
    
    # Sample question
    test_question = "能帮我找到苹果销量的相关信息吗"
    
    # Request payload
    payload = {
        "question": test_question
    }
    
    try:
        print(f"Testing endpoint: {url}")
        print(f"Question: {test_question}")
        print("-" * 50)
        
        # Make POST request
        response = requests.post(url, json=payload)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Success! Response received:")
            print(f"Plan: {json.dumps(result['plan'], indent=2, ensure_ascii=False)}")
            print(f"\nGenerated Python Code:\n{result['python_code']}")
        else:
            print(f"❌ Error: HTTP {response.status_code}")
            print(f"Response: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Connection Error: Make sure the FastAPI server is running on localhost:8000")
        print("To start the server, run: python backend/main.py")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

def test_health_endpoint():
    """Test the health check endpoint"""
    url = "http://localhost:8000/health"
    
    try:
        response = requests.get(url)
        if response.status_code == 200:
            print("✅ Health check passed!")
            print(f"Response: {response.json()}")
        else:
            print(f"❌ Health check failed: HTTP {response.status_code}")
    except Exception as e:
        print(f"❌ Health check error: {e}")

if __name__ == "__main__":
    print("Testing FastAPI Backend Endpoints")
    print("=" * 50)
    
    # Test health endpoint first
    print("\n1. Testing health endpoint...")
    test_health_endpoint()
    
    # Test main endpoint
    print("\n2. Testing generate-code endpoint...")
    test_generate_code_endpoint()
