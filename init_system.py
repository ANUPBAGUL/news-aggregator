#!/usr/bin/env python
# -*- coding: utf-8 -*-

import sys
import os

if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def check_environment():
    """Check if .env file exists and has required variables"""
    if not os.path.exists('.env'):
        print("[FAIL] .env file not found!")
        return False
    
    from dotenv import load_dotenv
    load_dotenv()
    
    required_vars = [
        'DATABASE_URL',
        'REDIS_URL',
        'CELERY_BROKER_URL',
        'CELERY_RESULT_BACKEND'
    ]
    
    missing = [var for var in required_vars if not os.getenv(var)]
    if missing:
        print(f"[FAIL] Missing environment variables: {', '.join(missing)}")
        return False
    
    print("[OK] Environment variables configured")
    return True

def check_database():
    """Check database connectivity and initialize schema"""
    try:
        from database import engine, init_db
        from sqlalchemy import text
        
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        
        print("[OK] Database connection successful")
        
        init_db()
        print("[OK] Database schema initialized")
        return True
    except Exception as e:
        print(f"[FAIL] Database error: {e}")
        return False

def check_redis():
    """Check Redis connectivity"""
    try:
        import redis
        from config import settings
        
        r = redis.Redis.from_url(settings.REDIS_URL, socket_connect_timeout=5)
        r.ping()
        print("[OK] Redis connection successful")
        return True
    except Exception as e:
        print(f"[FAIL] Redis error: {e}")
        return False

def initialize_sources():
    """Initialize default news sources"""
    try:
        from database import get_session
        from models import NewsSource
        from config import settings
        
        db = get_session()
        
        existing = db.query(NewsSource).count()
        if existing > 0:
            print(f"[OK] News sources already initialized ({existing} sources)")
            db.close()
            return True
        
        sources = [
            {
                "name": "Economic Times",
                "type": "rss",
                "url": "https://economictimes.indiatimes.com/markets/rssfeeds/1977021501.cms",
                "is_active": True
            },
            {
                "name": "Business Standard",
                "type": "rss",
                "url": "https://www.business-standard.com/rss/markets-106.rss",
                "is_active": True
            },
            {
                "name": "Mint",
                "type": "rss",
                "url": "https://www.livemint.com/rss/markets",
                "is_active": True
            },
            {
                "name": "MoneyControl",
                "type": "rss",
                "url": "https://www.moneycontrol.com/rss/business.xml",
                "is_active": True
            }
        ]
        
        for source_data in sources:
            source = NewsSource(**source_data)
            db.add(source)
        
        db.commit()
        print(f"[OK] Initialized {len(sources)} news sources")
        db.close()
        return True
    except Exception as e:
        print(f"[FAIL] Source initialization error: {e}")
        return False

def check_dependencies():
    """Check if all required Python packages are installed"""
    required_packages = [
        'fastapi',
        'sqlalchemy',
        'celery',
        'redis',
        'feedparser',
        'requests',
        'transformers',
        'torch'
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing.append(package)
    
    if missing:
        print(f"[FAIL] Missing packages: {', '.join(missing)}")
        print(f"   Run: pip install -r requirements.txt")
        return False
    
    print("[OK] All required packages installed")
    return True

def main():
    print("\n" + "="*50)
    print("News Aggregator System Initialization")
    print("="*50 + "\n")
    
    checks = [
        ("Environment", check_environment),
        ("Dependencies", check_dependencies),
        ("Database", check_database),
        ("Redis", check_redis),
        ("News Sources", initialize_sources),
    ]
    
    results = []
    for name, check_func in checks:
        print(f"Checking {name}...")
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"[FAIL] {name} check failed: {e}")
            results.append((name, False))
    
    print("\n" + "="*50)
    print("Initialization Summary")
    print("="*50)
    
    for name, result in results:
        status = "[OK]" if result else "[FAIL]"
        print(f"{status} {name}")
    
    all_passed = all(result for _, result in results)
    
    if all_passed:
        print("\n[OK] System ready! You can now start the services:")
        print("  1. Terminal 1: python main.py")
        print("  2. Terminal 2: celery -A tasks worker --loglevel=info")
        print("  3. Terminal 3: celery -A tasks beat --loglevel=info")
        return 0
    else:
        print("\n[FAIL] Please fix the errors above before starting the system")
        return 1

if __name__ == "__main__":
    sys.exit(main())
