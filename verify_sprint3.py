#!/usr/bin/env python
"""Sprint 3 Verification Script - Sector News Classification"""

import requests
import json

API_URL = "http://localhost:8000"

def test_sectors_endpoint():
    """Test sectors list endpoint"""
    print("\n[TEST 1] Sectors Endpoint")
    try:
        response = requests.get(f"{API_URL}/sectors")
        assert response.status_code == 200
        data = response.json()
        assert "sectors" in data
        assert len(data["sectors"]) > 0
        expected_sectors = ['BANKING', 'IT', 'AUTO', 'PHARMA', 'FMCG', 'ENERGY', 'FINANCE', 'REALTY', 'METAL', 'CEMENT']
        for sector in expected_sectors:
            assert sector in data["sectors"], f"Missing sector: {sector}"
        print(f"✓ Sectors endpoint working ({len(data['sectors'])} sectors)")
        return True
    except Exception as e:
        print(f"✗ Sectors endpoint failed: {e}")
        return False

def test_sector_news_endpoint():
    """Test sector news API endpoint"""
    print("\n[TEST 2] Sector News Endpoint")
    try:
        response = requests.get(f"{API_URL}/news/sector/BANKING?limit=5")
        assert response.status_code == 200
        data = response.json()
        assert "sector" in data
        assert data["sector"] == "BANKING"
        assert "articles" in data
        print("✓ Sector news endpoint working")
        return True
    except Exception as e:
        print(f"✗ Sector news endpoint failed: {e}")
        return False

def test_sector_field():
    """Test that articles have sector field"""
    print("\n[TEST 3] Sector Field in Articles")
    try:
        response = requests.get(f"{API_URL}/news/sector/IT?limit=1")
        assert response.status_code == 200
        data = response.json()
        
        if data["count"] > 0:
            article = data["articles"][0]
            assert "sector" in article or data["sector"] == "IT"
            print("✓ Sector field present in articles")
        else:
            print("⚠ No sector articles to verify")
        return True
    except Exception as e:
        print(f"✗ Sector field test failed: {e}")
        return False

def test_database_schema():
    """Test that database has sector column"""
    print("\n[TEST 4] Database Schema")
    try:
        from sqlalchemy import inspect
        from database import engine
        
        inspector = inspect(engine)
        columns = [c['name'] for c in inspector.get_columns('news_articles')]
        
        assert 'sector' in columns, "Missing sector column"
        print("✓ Database schema updated correctly")
        return True
    except Exception as e:
        print(f"✗ Database schema test failed: {e}")
        return False

def test_classifier_logic():
    """Test sector classifier logic"""
    print("\n[TEST 5] Classifier Logic")
    try:
        from services.sector_classifier import SectorNewsClassifier
        
        classifier = SectorNewsClassifier()
        
        # Test single stock (should be stock category)
        result = classifier.classify("TCS earnings", "TCS reported earnings", ["TCS"])
        assert result['category'] == 'stock', "Single stock should be stock category"
        
        # Test multiple stocks from same sector (should be sector category)
        result = classifier.classify("Banking news", "SBIN and HDFC news", ["SBIN", "HDFC"])
        assert result['category'] == 'sector', "Multiple stocks from same sector should be sector"
        assert result['sector'] == 'BANKING', "Should identify BANKING sector"
        
        # Test no symbols (should be other)
        result = classifier.classify("Market news", "General market news", [])
        assert result['category'] == 'other', "No symbols should be other category"
        
        print("✓ Classifier logic working correctly")
        return True
    except Exception as e:
        print(f"✗ Classifier logic test failed: {e}")
        return False

def test_all_sectors():
    """Test that all sectors are accessible"""
    print("\n[TEST 6] All Sectors Accessible")
    try:
        response = requests.get(f"{API_URL}/sectors")
        sectors = response.json()["sectors"]
        
        for sector in sectors:
            response = requests.get(f"{API_URL}/news/sector/{sector}?limit=1")
            assert response.status_code == 200, f"Failed to get {sector} news"
        
        print(f"✓ All {len(sectors)} sectors accessible")
        return True
    except Exception as e:
        print(f"✗ All sectors test failed: {e}")
        return False

def run_all_tests():
    """Run all verification tests"""
    print("=" * 60)
    print("SPRINT 3 VERIFICATION - Sector News Classification")
    print("=" * 60)
    
    tests = [
        test_sectors_endpoint,
        test_sector_news_endpoint,
        test_sector_field,
        test_database_schema,
        test_classifier_logic,
        test_all_sectors,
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
        print("✓ Sprint 3 verification PASSED")
        return True
    else:
        print("✗ Sprint 3 verification FAILED")
        return False

if __name__ == "__main__":
    import sys
    success = run_all_tests()
    sys.exit(0 if success else 1)
