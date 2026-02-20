#!/usr/bin/env python
"""
Real Dashboard - Actual health checks for all services
"""

import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import get_session
from models import NewsArticle, NewsSource
from logger import setup_logging, logger
import redis
from sqlalchemy import text

def check_database():
    """Check PostgreSQL connection"""
    try:
        import psycopg2
        conn = psycopg2.connect(
            host='localhost',
            port=5433,
            database='news_aggregator',
            user='news_user',
            password='news_password',
            connect_timeout=1
        )
        conn.close()
        return True, "Connected"
    except (psycopg2.OperationalError, psycopg2.Error, Exception) as e:
        error_msg = str(e).lower()
        if 'refused' in error_msg or 'could not connect' in error_msg or 'timeout' in error_msg:
            return False, "Connection refused"
        return False, f"Error: {str(e)[:30]}"

def check_redis():
    """Check Redis connection"""
    try:
        r = redis.Redis(host='localhost', port=6379, db=0, socket_connect_timeout=1, socket_timeout=1)
        pong = r.ping()
        if pong:
            return True, "Connected"
        return False, "No pong"
    except redis.ConnectionError as e:
        return False, f"Connection refused"
    except Exception as e:
        return False, f"Error: {str(e)[:50]}"

def check_api():
    """Check API health"""
    try:
        import requests
        response = requests.get('http://localhost:8000/health', timeout=1)
        if response.status_code == 200:
            return True, "Running"
        return False, f"Status {response.status_code}"
    except requests.exceptions.ConnectionError:
        return False, "Connection refused"
    except Exception as e:
        return False, f"Error: {str(e)[:50]}"

def get_metrics():
    """Get actual metrics from database"""
    try:
        import psycopg2
        conn = psycopg2.connect(
            host='localhost',
            port=5433,
            database='news_aggregator',
            user='news_user',
            password='news_password',
            connect_timeout=1
        )
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM news_articles")
        total = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM news_articles WHERE processed = true")
        processed = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM news_articles WHERE is_critical = true")
        critical = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM news_sources")
        sources = cursor.fetchone()[0]
        conn.close()
        
        return {
            "total_articles": total,
            "processed": processed,
            "critical": critical,
            "sources": sources
        }
    except Exception as e:
        return None

def print_dashboard():
    """Print real-time dashboard"""
    setup_logging()
    
    print("\n" + "="*70)
    print("  NEWS AGGREGATOR - REAL DASHBOARD")
    print("="*70 + "\n")
    
    # Check services
    api_ok, api_msg = check_api()
    db_ok, db_msg = check_database()
    redis_ok, redis_msg = check_redis()
    
    # Print status
    print("SERVICE STATUS:")
    print(f"  API:      {'✓ ' if api_ok else '✗ '}{api_msg}")
    print(f"  Database: {'✓ ' if db_ok else '✗ '}{db_msg}")
    print(f"  Redis:    {'✓ ' if redis_ok else '✗ '}{redis_msg}")
    print()
    
    # Get metrics
    if db_ok:
        metrics = get_metrics()
        if metrics:
            print("METRICS:")
            print(f"  Total Articles:    {metrics['total_articles']}")
            print(f"  Processed:         {metrics['processed']}")
            print(f"  Critical Alerts:   {metrics['critical']}")
            print(f"  News Sources:      {metrics['sources']}")
            print()
    
    # Overall status
    all_ok = api_ok and db_ok and redis_ok
    print("OVERALL STATUS: " + ("✓ ALL SYSTEMS OPERATIONAL" if all_ok else "✗ SOME SYSTEMS DOWN"))
    print(f"Last Check: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*70 + "\n")

if __name__ == "__main__":
    try:
        print_dashboard()
    except Exception as e:
        print(f"Error: {str(e)}")
        sys.exit(1)
