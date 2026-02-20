#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Test script to verify News Aggregator API is running
"""

import requests
import time
import json

BASE_URL = "http://localhost:8000"

def test_endpoint(method, endpoint, description):
    """Test an API endpoint"""
    try:
        url = f"{BASE_URL}{endpoint}"
        print(f"\n[TEST] {description}")
        print(f"  URL: {method} {url}")
        
        if method == "GET":
            response = requests.get(url, timeout=5)
        
        print(f"  Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"  Response: {json.dumps(data, indent=2)[:500]}...")
            print(f"  [PASS]")
            return True
        else:
            print(f"  [FAIL]: {response.text[:200]}")
            return False
    except Exception as e:
        print(f"  [ERROR]: {str(e)}")
        return False

def main():
    print("\n" + "="*70)
    print("NEWS AGGREGATOR API - TEST SUITE")
    print("="*70)
    
    print("\n[*] Waiting for API to be ready...")
    time.sleep(2)
    
    tests = [
        ("GET", "/health", "Health Check"),
        ("GET", "/sources", "Get News Sources"),
        ("GET", "/news/RELIANCE", "Get News for RELIANCE"),
        ("GET", "/news/TCS", "Get News for TCS"),
        ("GET", "/news/INFY", "Get News for INFY"),
        ("GET", "/news/trending", "Get Trending News"),
        ("GET", "/news/alerts?impact_level=high", "Get High Impact Alerts"),
        ("GET", "/news/alerts/critical", "Get Critical Alerts"),
        ("GET", "/metrics", "Get Prometheus Metrics"),
    ]
    
    passed = 0
    failed = 0
    
    for method, endpoint, description in tests:
        if test_endpoint(method, endpoint, description):
            passed += 1
        else:
            failed += 1
        time.sleep(0.5)
    
    print("\n" + "="*70)
    print(f"TEST RESULTS: {passed} passed, {failed} failed")
    print("="*70)
    
    if failed == 0:
        print("\n[SUCCESS] ALL TESTS PASSED - System is working correctly!")
        print("\nAPI Documentation: http://localhost:8000/docs")
        print("API Base URL: http://localhost:8000")
    else:
        print(f"\n[WARNING] {failed} test(s) failed - Check API is running")
    
    print("\n")

if __name__ == "__main__":
    main()
