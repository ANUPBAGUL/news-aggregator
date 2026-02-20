#!/usr/bin/env python
"""Sprint 4 Verification Script - Intelligence & Alerts"""

import requests

API_URL = "http://localhost:8000"

def test_critical_alerts_endpoint():
    """Test critical alerts endpoint"""
    print("\n[TEST 1] Critical Alerts Endpoint")
    try:
        response = requests.get(f"{API_URL}/news/alerts/critical?limit=5")
        assert response.status_code == 200
        data = response.json()
        assert "type" in data
        assert data["type"] == "critical_alerts"
        assert "articles" in data
        print("✓ Critical alerts endpoint working")
        return True
    except Exception as e:
        print(f"✗ Critical alerts endpoint failed: {e}")
        return False

def test_impact_score_field():
    """Test that articles have impact_score field"""
    print("\n[TEST 2] Impact Score Field")
    try:
        response = requests.get(f"{API_URL}/news/RELIANCE?limit=1")
        assert response.status_code == 200
        data = response.json()
        
        if data["count"] > 0:
            article = data["articles"][0]
            assert "impact_score" in article, "Missing impact_score field"
            assert 0 <= article["impact_score"] <= 1, "Impact score out of range"
            print(f"✓ Impact score field present (range: 0-1)")
        else:
            print("⚠ No articles to verify impact_score")
        return True
    except Exception as e:
        print(f"✗ Impact score field test failed: {e}")
        return False

def test_database_schema():
    """Test that database has alert fields"""
    print("\n[TEST 3] Database Schema")
    try:
        from sqlalchemy import inspect
        from database import engine
        
        inspector = inspect(engine)
        columns = [c['name'] for c in inspector.get_columns('news_articles')]
        
        required_columns = ['is_critical', 'impact_score']
        for col in required_columns:
            assert col in columns, f"Missing column: {col}"
        
        print("✓ Database schema updated correctly")
        return True
    except Exception as e:
        print(f"✗ Database schema test failed: {e}")
        return False

def test_impact_scorer():
    """Test impact scorer logic"""
    print("\n[TEST 4] Impact Scorer Logic")
    try:
        from services.impact_scorer import ImpactScorer
        
        scorer = ImpactScorer()
        
        # Test high impact article
        article = {
            'event_type': 'REGULATORY',
            'sentiment': 'negative',
            'market_impact': 'bearish',
            'category': 'market'
        }
        score = scorer.score(article)
        assert score > 0.7, f"Expected high score, got {score}"
        
        # Test low impact article
        article = {
            'event_type': None,
            'sentiment': 'neutral',
            'market_impact': 'neutral',
            'category': 'stock'
        }
        score = scorer.score(article)
        assert score < 0.3, f"Expected low score, got {score}"
        
        # Test score range
        assert 0 <= score <= 1, "Score out of range"
        
        print("✓ Impact scorer logic working correctly")
        return True
    except Exception as e:
        print(f"✗ Impact scorer test failed: {e}")
        return False

def test_alert_system():
    """Test alert system logic"""
    print("\n[TEST 5] Alert System Logic")
    try:
        from services.alert_system import AlertSystem
        
        alert_system = AlertSystem()
        
        # Test critical keyword detection
        article = {
            'title': 'Market crash alert',
            'content': 'Circuit breaker triggered'
        }
        assert alert_system.should_alert(article, 0.5), "Should detect crash keyword"
        
        # Test high impact + negative
        article = {
            'title': 'Earnings miss',
            'content': 'Company misses earnings',
            'sentiment': 'negative'
        }
        assert alert_system.should_alert(article, 0.8), "Should alert on high impact + negative"
        
        # Test market bearish
        article = {
            'title': 'Market decline',
            'content': 'Market falls',
            'category': 'market',
            'market_impact': 'bearish'
        }
        assert alert_system.should_alert(article, 0.7), "Should alert on market bearish"
        
        print("✓ Alert system logic working correctly")
        return True
    except Exception as e:
        print(f"✗ Alert system test failed: {e}")
        return False

def test_impact_score_in_endpoints():
    """Test impact_score in all endpoints"""
    print("\n[TEST 6] Impact Score in All Endpoints")
    try:
        endpoints = [
            "/news/trending",
            "/news/alerts",
            "/news/market",
        ]
        
        for endpoint in endpoints:
            response = requests.get(f"{API_URL}{endpoint}?limit=1")
            assert response.status_code == 200
            data = response.json()
            
            if data.get("count", 0) > 0:
                article = data["articles"][0]
                assert "impact_score" in article, f"Missing impact_score in {endpoint}"
        
        print("✓ Impact score present in all endpoints")
        return True
    except Exception as e:
        print(f"✗ Impact score endpoints test failed: {e}")
        return False

def run_all_tests():
    """Run all verification tests"""
    print("=" * 60)
    print("SPRINT 4 VERIFICATION - Intelligence & Alerts")
    print("=" * 60)
    
    tests = [
        test_critical_alerts_endpoint,
        test_impact_score_field,
        test_database_schema,
        test_impact_scorer,
        test_alert_system,
        test_impact_score_in_endpoints,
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
        print("✓ Sprint 4 verification PASSED")
        return True
    else:
        print("✗ Sprint 4 verification FAILED")
        return False

if __name__ == "__main__":
    import sys
    success = run_all_tests()
    sys.exit(0 if success else 1)
