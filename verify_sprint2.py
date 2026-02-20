#!/usr/bin/env python
"""Sprint 2 Verification Script - Market News Classification"""

import requests
import json
from datetime import datetime

API_URL = "http://localhost:8000"

def test_market_news_endpoint():
    """Test market news API endpoint"""
    print("\n[TEST 1] Market News Endpoint")
    try:
        response = requests.get(f"{API_URL}/news/market?limit=5")
        assert response.status_code == 200, f"Expected 200, got {response.status_code}"
        data = response.json()
        assert "category" in data, "Missing 'category' field"
        assert data["category"] == "market", "Category should be 'market'"
        assert "articles" in data, "Missing 'articles' field"
        print("✓ Market news endpoint working")
        return True
    except Exception as e:
        print(f"✗ Market news endpoint failed: {e}")
        return False

def test_market_impact_filtering():
    """Test market impact filtering"""
    print("\n[TEST 2] Market Impact Filtering")
    try:
        # Test bullish filter
        response = requests.get(f"{API_URL}/news/market?impact=bullish&limit=5")
        assert response.status_code == 200
        data = response.json()
        assert data["impact_filter"] == "bullish"
        
        # Test bearish filter
        response = requests.get(f"{API_URL}/news/market?impact=bearish&limit=5")
        assert response.status_code == 200
        data = response.json()
        assert data["impact_filter"] == "bearish"
        
        print("✓ Market impact filtering working")
        return True
    except Exception as e:
        print(f"✗ Market impact filtering failed: {e}")
        return False

def test_classifier_fields():
    """Test that articles have classification fields"""
    print("\n[TEST 3] Classification Fields")
    try:
        response = requests.get(f"{API_URL}/news/market?limit=1")
        assert response.status_code == 200
        data = response.json()
        
        if data["count"] > 0:
            article = data["articles"][0]
            assert "event_type" in article, "Missing 'event_type' field"
            assert "market_impact" in article, "Missing 'market_impact' field"
            assert "sentiment" in article, "Missing 'sentiment' field"
            print("✓ Classification fields present")
        else:
            print("⚠ No market articles to verify fields")
        return True
    except Exception as e:
        print(f"✗ Classification fields test failed: {e}")
        return False

def test_database_schema():
    """Test that database has new columns"""
    print("\n[TEST 4] Database Schema")
    try:
        from sqlalchemy import inspect
        from database import engine
        from models import NewsArticle
        
        inspector = inspect(engine)
        columns = [c['name'] for c in inspector.get_columns('news_articles')]
        
        required_columns = ['category', 'market_impact', 'event_type']
        for col in required_columns:
            assert col in columns, f"Missing column: {col}"
        
        print("✓ Database schema updated correctly")
        return True
    except Exception as e:
        print(f"✗ Database schema test failed: {e}")
        return False

def test_classifier_logic():
    """Test market classifier logic"""
    print("\n[TEST 5] Classifier Logic")
    try:
        from services.market_classifier import MarketNewsClassifier
        
        classifier = MarketNewsClassifier()
        
        # Test stock news (has symbols)
        result = classifier.classify("TCS earnings", "TCS reported Q3 earnings", ["TCS"])
        assert result['category'] == 'stock', "Should classify as stock when symbols present"
        
        # Test market news (RBI keyword)
        result = classifier.classify("RBI announces", "Reserve bank announces new policy", [])
        assert result['category'] == 'market', "Should classify as market for RBI news"
        assert result['event_type'] == 'RBI', "Should identify RBI event"
        
        # Test bullish impact
        result = classifier.classify("Market surge", "Sensex surge rally", [])
        assert result['market_impact'] == 'bullish', "Should detect bullish impact"
        
        # Test bearish impact
        result = classifier.classify("Market crash", "Sensex crash decline", [])
        assert result['market_impact'] == 'bearish', "Should detect bearish impact"
        
        print("✓ Classifier logic working correctly")
        return True
    except Exception as e:
        print(f"✗ Classifier logic test failed: {e}")
        return False

def run_all_tests():
    """Run all verification tests"""
    print("=" * 60)
    print("SPRINT 2 VERIFICATION - Market News Classification")
    print("=" * 60)
    
    tests = [
        test_market_news_endpoint,
        test_market_impact_filtering,
        test_classifier_fields,
        test_database_schema,
        test_classifier_logic,
    ]
    
    results = []
    for test in tests:
        try:
            results.append(test())
        except Exception as e:
            print(f"Test execution error: {e}")
            results.append(False)
    
    print("\n" + "=" * 60)
    passed = sum(results)
    total = len(results)
    print(f"RESULTS: {passed}/{total} tests passed")
    print("=" * 60)
    
    if passed == total:
        print("✓ Sprint 2 verification PASSED")
        return True
    else:
        print("✗ Sprint 2 verification FAILED")
        return False

if __name__ == "__main__":
    import sys
    success = run_all_tests()
    sys.exit(0 if success else 1)
