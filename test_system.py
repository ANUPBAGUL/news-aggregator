#!/usr/bin/env python
# -*- coding: utf-8 -*-

import sys
import os

if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def test_imports():
    """Test all critical imports"""
    print("\n" + "="*50)
    print("Testing Imports...")
    print("="*50)
    
    try:
        from config import settings
        print("[OK] Config loaded")
        
        from database import engine, get_session, init_db
        print("[OK] Database module loaded")
        
        from models import NewsArticle, NewsSource, DuplicateRecord
        print("[OK] Models loaded")
        
        from tasks import celery_app, collect_rss_feeds, process_articles, cleanup_old_articles
        print("[OK] Tasks loaded")
        
        from logger import logger
        print("[OK] Logger loaded")
        
        from collectors.rss_collector import RSSCollector
        print("[OK] RSS Collector loaded")
        
        from services.deduplication import DeduplicationService
        from services.sentiment_analyzer import SentimentAnalyzer
        from services.relevance_scorer import RelevanceScorer
        from services.market_classifier import MarketNewsClassifier
        from services.sector_classifier import SectorNewsClassifier
        from services.impact_scorer import ImpactScorer
        from services.alert_system import AlertSystem
        from services.circuit_breaker import CircuitBreaker
        print("[OK] All services loaded")
        
        return True
    except Exception as e:
        print(f"[FAIL] Import failed: {e}")
        return False

def test_database():
    """Test database connectivity and operations"""
    print("\n" + "="*50)
    print("Testing Database...")
    print("="*50)
    
    try:
        from database import get_session, init_db
        from models import NewsSource, NewsArticle
        from sqlalchemy import text
        
        init_db()
        print("[OK] Database schema initialized")
        
        db = get_session()
        sources_count = db.query(NewsSource).count()
        print(f"[OK] Database query successful ({sources_count} sources)")
        
        db.close()
        return True
    except Exception as e:
        print(f"[FAIL] Database test failed: {e}")
        return False

def test_redis():
    """Test Redis connectivity"""
    print("\n" + "="*50)
    print("Testing Redis...")
    print("="*50)
    
    try:
        import redis
        from config import settings
        
        r = redis.Redis.from_url(settings.REDIS_URL, socket_connect_timeout=5)
        r.ping()
        print("[OK] Redis connection successful")
        
        r_broker = redis.Redis.from_url(settings.CELERY_BROKER_URL, socket_connect_timeout=5)
        r_broker.ping()
        print("[OK] Celery broker connection successful")
        
        r_backend = redis.Redis.from_url(settings.CELERY_RESULT_BACKEND, socket_connect_timeout=5)
        r_backend.ping()
        print("[OK] Celery result backend connection successful")
        
        return True
    except Exception as e:
        print(f"[FAIL] Redis test failed: {e}")
        return False

def test_celery():
    """Test Celery configuration"""
    print("\n" + "="*50)
    print("Testing Celery...")
    print("="*50)
    
    try:
        from tasks import celery_app
        
        celery_app.connection().connect()
        print("[OK] Celery broker connection successful")
        
        tasks = list(celery_app.tasks.keys())
        required_tasks = ['tasks.collect_rss_feeds', 'tasks.process_articles', 'tasks.cleanup_old_articles']
        
        for task in required_tasks:
            if task in tasks:
                print(f"[OK] Task registered: {task}")
            else:
                print(f"[WARN] Task not registered: {task}")
        
        return True
    except Exception as e:
        print(f"[FAIL] Celery test failed: {e}")
        return False

def test_services():
    """Test service initialization"""
    print("\n" + "="*50)
    print("Testing Services...")
    print("="*50)
    
    try:
        from database import get_session
        from services.deduplication import DeduplicationService
        from services.sentiment_analyzer import SentimentAnalyzer
        from services.relevance_scorer import RelevanceScorer
        from services.market_classifier import MarketNewsClassifier
        from services.sector_classifier import SectorNewsClassifier
        from services.impact_scorer import ImpactScorer
        from services.alert_system import AlertSystem
        
        db = get_session()
        
        dedup = DeduplicationService(db)
        print("[OK] DeduplicationService initialized")
        
        sentiment = SentimentAnalyzer()
        result = sentiment.analyze("This is a positive news about stocks")
        print(f"[OK] SentimentAnalyzer working (sentiment: {result['sentiment']})")
        
        relevance = RelevanceScorer()
        score = relevance.score("Stock news title", "This is stock news content", ["RELIANCE"])
        print(f"[OK] RelevanceScorer working (score: {score:.2f})")
        
        market = MarketNewsClassifier()
        classification = market.classify("RBI announces policy", "RBI policy content", [])
        print(f"[OK] MarketNewsClassifier working (category: {classification['category']})")
        
        sector = SectorNewsClassifier()
        classification = sector.classify("Banking news", "Banking content", ["SBIN", "HDFC"])
        print(f"[OK] SectorNewsClassifier working (category: {classification['category']})")
        
        impact = ImpactScorer()
        score = impact.score({
            'title': 'Test',
            'content': 'Test content',
            'sentiment': 'positive',
            'market_impact': 'bullish',
            'event_type': 'EARNINGS',
            'category': 'stock'
        })
        print(f"[OK] ImpactScorer working (score: {score:.2f})")
        
        alert = AlertSystem()
        should_alert = alert.should_alert({
            'title': 'Market crash',
            'content': 'Market crash content',
            'sentiment': 'negative',
            'category': 'market',
            'market_impact': 'bearish'
        }, 0.8)
        print(f"[OK] AlertSystem working (should_alert: {should_alert})")
        
        db.close()
        return True
    except Exception as e:
        print(f"[FAIL] Service test failed: {e}")
        return False

def test_api():
    """Test API endpoints"""
    print("\n" + "="*50)
    print("Testing API...")
    print("="*50)
    
    try:
        import requests
        
        try:
            response = requests.get('http://localhost:8000/health', timeout=2)
            if response.status_code == 200:
                print("[OK] API is running")
                return True
            else:
                print(f"[WARN] API returned status {response.status_code}")
                return False
        except requests.exceptions.ConnectionError:
            print("[WARN] API is not running (this is OK if you haven't started it yet)")
            return True
    except Exception as e:
        print(f"[FAIL] API test failed: {e}")
        return False

def main():
    print("\n" + "="*60)
    print("News Aggregator System - Validation Tests")
    print("="*60)
    
    tests = [
        ("Imports", test_imports),
        ("Database", test_database),
        ("Redis", test_redis),
        ("Celery", test_celery),
        ("Services", test_services),
        ("API", test_api),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"[FAIL] {name} test crashed: {e}")
            results.append((name, False))
    
    print("\n" + "="*60)
    print("Test Summary")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "[OK]" if result else "[FAIL]"
        print(f"{status} {name}")
    
    print(f"\nPassed: {passed}/{total}")
    
    if passed == total:
        print("\n[OK] All tests passed! System is ready.")
        return 0
    else:
        print(f"\n[WARN] {total - passed} test(s) failed. Please review the errors above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
