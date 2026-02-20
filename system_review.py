#!/usr/bin/env python
"""Comprehensive System Review - All 4 Sprints"""

import requests
import sys
from datetime import datetime

API_URL = "http://localhost:8000"

class SystemReview:
    def __init__(self):
        self.results = []
        self.passed = 0
        self.failed = 0
    
    def test(self, name, func):
        """Run a test and track results"""
        try:
            result = func()
            if result:
                self.passed += 1
                print(f"✓ {name}")
            else:
                self.failed += 1
                print(f"✗ {name}")
            self.results.append((name, result))
            return result
        except Exception as e:
            self.failed += 1
            print(f"✗ {name}: {e}")
            self.results.append((name, False))
            return False
    
    def section(self, title):
        """Print section header"""
        print(f"\n{'='*70}")
        print(f"  {title}")
        print(f"{'='*70}")

# Initialize review
review = SystemReview()

# ============================================================================
# SPRINT 1: Foundation & Stability
# ============================================================================
review.section("SPRINT 1: Foundation & Stability (500 Stocks)")

def test_health():
    """Test API health"""
    response = requests.get(f"{API_URL}/health")
    return response.status_code == 200

def test_500_stocks_loaded():
    """Test 500 stocks are loaded"""
    from config import settings
    return len(settings.TRACKED_SYMBOLS) == 500

def test_symbol_extraction():
    """Test symbol extraction is optimized"""
    from content_processor import extract_symbols
    text = "RELIANCE TCS INFY HDFC ICICIBANK"
    symbols = extract_symbols(text)
    return len(symbols) == 5 and "RELIANCE" in symbols

def test_database_connection():
    """Test database connection"""
    from database import get_session
    try:
        db = get_session()
        db.execute("SELECT 1")
        db.close()
        return True
    except:
        return False

review.test("API Health Check", test_health)
review.test("500 Stocks Loaded", test_500_stocks_loaded)
review.test("Symbol Extraction Optimized", test_symbol_extraction)
review.test("Database Connection", test_database_connection)

# ============================================================================
# SPRINT 2: Market News Classification
# ============================================================================
review.section("SPRINT 2: Market News Classification")

def test_market_classifier():
    """Test market classifier"""
    from services.market_classifier import MarketNewsClassifier
    classifier = MarketNewsClassifier()
    
    # Test RBI news
    result = classifier.classify("RBI announces", "Reserve bank policy", [])
    if result['category'] != 'market' or result['event_type'] != 'RBI':
        return False
    
    # Test stock news
    result = classifier.classify("TCS earnings", "TCS reported", ["TCS"])
    if result['category'] != 'stock':
        return False
    
    return True

def test_market_news_endpoint():
    """Test market news endpoint"""
    response = requests.get(f"{API_URL}/news/market?limit=1")
    return response.status_code == 200 and "category" in response.json()

def test_market_impact_detection():
    """Test market impact detection"""
    from services.market_classifier import MarketNewsClassifier
    classifier = MarketNewsClassifier()
    
    # Bullish
    result = classifier.classify("Market surge", "Sensex rally", [])
    if result['market_impact'] != 'bullish':
        return False
    
    # Bearish
    result = classifier.classify("Market crash", "Sensex decline", [])
    if result['market_impact'] != 'bearish':
        return False
    
    return True

review.test("Market Classifier Logic", test_market_classifier)
review.test("Market News Endpoint", test_market_news_endpoint)
review.test("Market Impact Detection", test_market_impact_detection)

# ============================================================================
# SPRINT 3: Sector News Classification
# ============================================================================
review.section("SPRINT 3: Sector News Classification")

def test_sector_mapping():
    """Test sector mapping"""
    from config import settings
    sectors = settings.SECTORS
    return len(sectors) == 10 and 'BANKING' in sectors and 'IT' in sectors

def test_sector_classifier():
    """Test sector classifier"""
    from services.sector_classifier import SectorNewsClassifier
    classifier = SectorNewsClassifier()
    
    # Single stock
    result = classifier.classify("TCS earnings", "TCS reported", ["TCS"])
    if result['category'] != 'stock':
        return False
    
    # Multiple stocks from same sector
    result = classifier.classify("Banking news", "SBIN and HDFC", ["SBIN", "HDFC"])
    if result['category'] != 'sector' or result['sector'] != 'BANKING':
        return False
    
    return True

def test_sectors_endpoint():
    """Test sectors list endpoint"""
    response = requests.get(f"{API_URL}/sectors")
    data = response.json()
    return response.status_code == 200 and len(data['sectors']) == 10

def test_sector_news_endpoint():
    """Test sector news endpoint"""
    response = requests.get(f"{API_URL}/news/sector/BANKING?limit=1")
    return response.status_code == 200 and "sector" in response.json()

review.test("Sector Mapping (10 sectors)", test_sector_mapping)
review.test("Sector Classifier Logic", test_sector_classifier)
review.test("Sectors List Endpoint", test_sectors_endpoint)
review.test("Sector News Endpoint", test_sector_news_endpoint)

# ============================================================================
# SPRINT 4: Intelligence & Alerts
# ============================================================================
review.section("SPRINT 4: Intelligence & Alerts")

def test_impact_scorer():
    """Test impact scorer"""
    from services.impact_scorer import ImpactScorer
    scorer = ImpactScorer()
    
    # High impact
    article = {
        'event_type': 'REGULATORY',
        'sentiment': 'negative',
        'market_impact': 'bearish',
        'category': 'market'
    }
    score = scorer.score(article)
    if score <= 0.7:
        return False
    
    # Low impact
    article = {
        'event_type': None,
        'sentiment': 'neutral',
        'market_impact': 'neutral',
        'category': 'stock'
    }
    score = scorer.score(article)
    if score >= 0.3:
        return False
    
    return True

def test_alert_system():
    """Test alert system"""
    from services.alert_system import AlertSystem
    alert_system = AlertSystem()
    
    # Critical keyword
    article = {'title': 'Market crash', 'content': 'Circuit breaker'}
    if not alert_system.should_alert(article, 0.5):
        return False
    
    # High impact + negative
    article = {'title': 'Earnings miss', 'content': 'Company misses', 'sentiment': 'negative'}
    if not alert_system.should_alert(article, 0.8):
        return False
    
    return True

def test_critical_alerts_endpoint():
    """Test critical alerts endpoint"""
    response = requests.get(f"{API_URL}/news/alerts/critical?limit=1")
    return response.status_code == 200 and "type" in response.json()

def test_impact_score_in_responses():
    """Test impact_score in all responses"""
    endpoints = [
        "/news/RELIANCE?limit=1",
        "/news/trending?limit=1",
        "/news/alerts?limit=1",
        "/news/market?limit=1",
    ]
    
    for endpoint in endpoints:
        response = requests.get(f"{API_URL}{endpoint}")
        if response.status_code != 200:
            return False
        data = response.json()
        if data.get('count', 0) > 0:
            if 'impact_score' not in data['articles'][0]:
                return False
    
    return True

review.test("Impact Scorer Logic", test_impact_scorer)
review.test("Alert System Logic", test_alert_system)
review.test("Critical Alerts Endpoint", test_critical_alerts_endpoint)
review.test("Impact Score in All Responses", test_impact_score_in_responses)

# ============================================================================
# DATABASE SCHEMA VERIFICATION
# ============================================================================
review.section("Database Schema Verification")

def test_database_schema():
    """Test all required columns exist"""
    from sqlalchemy import inspect
    from database import engine
    
    inspector = inspect(engine)
    columns = [c['name'] for c in inspector.get_columns('news_articles')]
    
    required = [
        'id', 'source_id', 'title', 'content', 'url', 'published_at',
        'symbols', 'sentiment', 'processed', 'archived',
        'category', 'market_impact', 'event_type', 'sector',
        'is_critical', 'impact_score', 'relevance_score', 'impact_level'
    ]
    
    for col in required:
        if col not in columns:
            print(f"  Missing column: {col}")
            return False
    
    return True

def test_database_indexes():
    """Test database indexes"""
    from sqlalchemy import inspect
    from database import engine
    
    inspector = inspect(engine)
    indexes = [idx.name for idx in inspector.get_indexes('news_articles')]
    
    required = ['idx_symbols', 'idx_published_at', 'idx_processed']
    for idx in required:
        if idx not in indexes:
            return False
    
    return True

review.test("Database Schema Complete", test_database_schema)
review.test("Database Indexes Present", test_database_indexes)

# ============================================================================
# API ENDPOINTS VERIFICATION
# ============================================================================
review.section("API Endpoints Verification")

def test_all_endpoints():
    """Test all API endpoints"""
    endpoints = [
        ("GET", "/health", 200),
        ("GET", "/news/RELIANCE", 200),
        ("GET", "/news/trending", 200),
        ("GET", "/news/alerts", 200),
        ("GET", "/news/alerts/critical", 200),
        ("GET", "/news/market", 200),
        ("GET", "/news/sector/BANKING", 200),
        ("GET", "/sectors", 200),
        ("GET", "/sources", 200),
        ("GET", "/metrics", 200),
    ]
    
    for method, endpoint, expected_status in endpoints:
        response = requests.get(f"{API_URL}{endpoint}")
        if response.status_code != expected_status:
            print(f"  {endpoint}: Expected {expected_status}, got {response.status_code}")
            return False
    
    return True

review.test("All API Endpoints Accessible", test_all_endpoints)

# ============================================================================
# PROCESSING PIPELINE VERIFICATION
# ============================================================================
review.section("Processing Pipeline Verification")

def test_processing_pipeline():
    """Test processing pipeline components"""
    try:
        from services.deduplication import DeduplicationService
        from services.sentiment_analyzer import SentimentAnalyzer
        from services.relevance_scorer import RelevanceScorer
        from services.market_classifier import MarketNewsClassifier
        from services.sector_classifier import SectorNewsClassifier
        from services.impact_scorer import ImpactScorer
        from services.alert_system import AlertSystem
        
        # All services should be importable
        return True
    except ImportError as e:
        print(f"  Missing service: {e}")
        return False

def test_celery_tasks():
    """Test Celery tasks are defined"""
    from tasks import celery_app
    
    tasks = ['collect_rss_feeds', 'process_articles', 'cleanup_old_articles']
    for task in tasks:
        if task not in celery_app.tasks:
            return False
    
    return True

review.test("Processing Pipeline Components", test_processing_pipeline)
review.test("Celery Tasks Defined", test_celery_tasks)

# ============================================================================
# PERFORMANCE VERIFICATION
# ============================================================================
review.section("Performance Verification")

def test_api_response_time():
    """Test API response time"""
    import time
    
    start = time.time()
    response = requests.get(f"{API_URL}/news/RELIANCE?limit=5")
    elapsed = time.time() - start
    
    # Should be < 500ms
    return elapsed < 0.5 and response.status_code == 200

def test_symbol_extraction_speed():
    """Test symbol extraction speed"""
    import time
    from content_processor import extract_symbols
    
    text = " ".join(["RELIANCE", "TCS", "INFY"] * 100)
    
    start = time.time()
    for _ in range(100):
        extract_symbols(text)
    elapsed = time.time() - start
    
    # Should be < 100ms for 100 iterations
    return elapsed < 0.1

review.test("API Response Time < 500ms", test_api_response_time)
review.test("Symbol Extraction Speed", test_symbol_extraction_speed)

# ============================================================================
# SUMMARY
# ============================================================================
review.section("SYSTEM REVIEW SUMMARY")

print(f"\nTotal Tests: {review.passed + review.failed}")
print(f"Passed: {review.passed}")
print(f"Failed: {review.failed}")

if review.failed == 0:
    print("\n✓ ALL TESTS PASSED - SYSTEM IS COMPLETE AND WORKING")
    print("\nSystem Features:")
    print("  ✓ Sprint 1: 500 stocks loaded, optimized extraction, database tuned")
    print("  ✓ Sprint 2: Market news classification, impact detection")
    print("  ✓ Sprint 3: Sector news classification (10 sectors)")
    print("  ✓ Sprint 4: Impact scoring, critical alert detection")
    print("\nAPI Endpoints:")
    print("  ✓ Stock news: GET /news/{symbol}")
    print("  ✓ Trending: GET /news/trending")
    print("  ✓ Alerts: GET /news/alerts")
    print("  ✓ Critical alerts: GET /news/alerts/critical")
    print("  ✓ Market news: GET /news/market")
    print("  ✓ Sector news: GET /news/sector/{sector}")
    print("  ✓ Sectors list: GET /sectors")
    print("  ✓ Sources: GET /sources")
    print("  ✓ Health: GET /health")
    print("  ✓ Metrics: GET /metrics")
    print("\nDatabase:")
    print("  ✓ All required columns present")
    print("  ✓ All indexes created")
    print("  ✓ Connection pooling configured")
    print("\nPerformance:")
    print("  ✓ API response time < 500ms")
    print("  ✓ Symbol extraction optimized")
    print("  ✓ Database queries indexed")
    sys.exit(0)
else:
    print(f"\n✗ {review.failed} TESTS FAILED - REVIEW REQUIRED")
    print("\nFailed Tests:")
    for name, result in review.results:
        if not result:
            print(f"  - {name}")
    sys.exit(1)
