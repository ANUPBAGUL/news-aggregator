#!/usr/bin/env python3
"""
Sprint 1 Verification Script
Run this to verify Sprint 1 is complete
"""

import sys
import requests
from stocks_500 import TOP_500_STOCKS
from config import settings

def test_stocks_loaded():
    """Test 1: Verify 500 stocks loaded"""
    print("✓ Test 1: Checking 500 stocks loaded...")
    assert len(TOP_500_STOCKS) == 500, f"Expected 500, got {len(TOP_500_STOCKS)}"
    print(f"  ✓ 500 stocks loaded successfully")
    return True

def test_symbol_extraction():
    """Test 2: Verify symbol extraction works"""
    print("✓ Test 2: Checking symbol extraction...")
    from content_processor import extract_symbols
    
    text = "RELIANCE and TCS announced merger talks. INFY also involved."
    symbols = extract_symbols(text)
    
    assert "RELIANCE" in symbols, "RELIANCE not extracted"
    assert "TCS" in symbols, "TCS not extracted"
    assert "INFY" in symbols, "INFY not extracted"
    print(f"  ✓ Symbol extraction working: {symbols}")
    return True

def test_api_health():
    """Test 3: Verify API is running"""
    print("✓ Test 3: Checking API health...")
    try:
        response = requests.get("http://localhost:8000/health", timeout=5)
        assert response.status_code == 200, f"API returned {response.status_code}"
        print(f"  ✓ API is healthy")
        return True
    except Exception as e:
        print(f"  ✗ API not running: {e}")
        return False

def test_database():
    """Test 4: Verify database connection"""
    print("✓ Test 4: Checking database...")
    try:
        from database import get_session
        db = get_session()
        result = db.execute("SELECT 1")
        db.close()
        print(f"  ✓ Database connected")
        return True
    except Exception as e:
        print(f"  ✗ Database error: {e}")
        return False

def test_api_endpoints():
    """Test 5: Verify API endpoints"""
    print("✓ Test 5: Checking API endpoints...")
    try:
        # Test trending endpoint
        response = requests.get("http://localhost:8000/news/trending", timeout=5)
        assert response.status_code == 200, f"Trending returned {response.status_code}"
        print(f"  ✓ /news/trending working")
        
        # Test symbol endpoint
        response = requests.get("http://localhost:8000/news/RELIANCE", timeout=5)
        assert response.status_code == 200, f"Symbol returned {response.status_code}"
        print(f"  ✓ /news/{{symbol}} working")
        
        # Test sources endpoint
        response = requests.get("http://localhost:8000/sources", timeout=5)
        assert response.status_code == 200, f"Sources returned {response.status_code}"
        print(f"  ✓ /sources working")
        
        return True
    except Exception as e:
        print(f"  ✗ API endpoint error: {e}")
        return False

def main():
    print("\n" + "="*50)
    print("SPRINT 1 VERIFICATION")
    print("="*50 + "\n")
    
    tests = [
        test_stocks_loaded,
        test_symbol_extraction,
        test_api_health,
        test_database,
        test_api_endpoints,
    ]
    
    results = []
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            print(f"  ✗ Test failed: {e}")
            results.append(False)
        print()
    
    print("="*50)
    passed = sum(results)
    total = len(results)
    print(f"RESULTS: {passed}/{total} tests passed")
    print("="*50 + "\n")
    
    if passed == total:
        print("✅ SPRINT 1 COMPLETE!")
        print("\nNext steps:")
        print("1. Commit changes: git add . && git commit -m 'Sprint 1: 500 stocks loaded'")
        print("2. Start Sprint 2: Market News Classification")
        return 0
    else:
        print("❌ SPRINT 1 INCOMPLETE")
        print("\nFix the failing tests and try again")
        return 1

if __name__ == "__main__":
    sys.exit(main())
