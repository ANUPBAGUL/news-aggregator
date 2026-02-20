#!/usr/bin/env python
"""
Troubleshooting and Diagnostic Script
Helps identify and fix common issues with the News Aggregator System
"""

import sys
import os
from datetime import datetime

class Diagnostics:
    def __init__(self):
        self.issues = []
        self.warnings = []
    
    def check_all(self):
        """Run all diagnostic checks"""
        print("\n" + "="*60)
        print("News Aggregator System - Diagnostics")
        print("="*60 + "\n")
        
        self.check_environment()
        self.check_database()
        self.check_redis()
        self.check_celery()
        self.check_api()
        self.check_sources()
        self.check_articles()
        
        self.print_report()
    
    def check_environment(self):
        """Check environment configuration"""
        print("Checking Environment...")
        
        if not os.path.exists('.env'):
            self.issues.append("Missing .env file")
            return
        
        try:
            from config import settings
            print(f"  ✓ API Host: {settings.API_HOST}:{settings.API_PORT}")
            print(f"  ✓ Market Hours: {settings.MARKET_OPEN} - {settings.MARKET_CLOSE}")
            print(f"  ✓ Tracked Symbols: {len(settings.TRACKED_SYMBOLS)}")
            print(f"  ✓ RSS Feeds: {len(settings.RSS_FEEDS)}")
        except Exception as e:
            self.issues.append(f"Configuration error: {e}")
    
    def check_database(self):
        """Check database connectivity and schema"""
        print("\nChecking Database...")
        
        try:
            from database import engine, get_session
            from models import NewsSource, NewsArticle
            from sqlalchemy import text
            
            # Test connection
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            print("  ✓ Database connection successful")
            
            # Check tables
            db = get_session()
            
            sources_count = db.query(NewsSource).count()
            articles_count = db.query(NewsArticle).count()
            processed_count = db.query(NewsArticle).filter(NewsArticle.processed == True).count()
            
            print(f"  ✓ News Sources: {sources_count}")
            print(f"  ✓ Total Articles: {articles_count}")
            print(f"  ✓ Processed Articles: {processed_count}")
            
            if sources_count == 0:
                self.warnings.append("No news sources configured. Run: python init_system.py")
            
            db.close()
        except Exception as e:
            self.issues.append(f"Database error: {e}")
    
    def check_redis(self):
        """Check Redis connectivity"""
        print("\nChecking Redis...")
        
        try:
            import redis
            from config import settings
            
            r = redis.Redis.from_url(settings.REDIS_URL, socket_connect_timeout=5)
            r.ping()
            print("  ✓ Redis connection successful")
            
            # Check Celery broker
            r_broker = redis.Redis.from_url(settings.CELERY_BROKER_URL, socket_connect_timeout=5)
            r_broker.ping()
            print("  ✓ Celery broker connection successful")
            
            # Check result backend
            r_backend = redis.Redis.from_url(settings.CELERY_RESULT_BACKEND, socket_connect_timeout=5)
            r_backend.ping()
            print("  ✓ Celery result backend connection successful")
        except Exception as e:
            self.issues.append(f"Redis error: {e}")
    
    def check_celery(self):
        """Check Celery configuration"""
        print("\nChecking Celery...")
        
        try:
            from tasks import celery_app
            
            # Check broker connection
            try:
                celery_app.connection().connect()
                print("  ✓ Celery broker connection successful")
            except Exception as e:
                self.issues.append(f"Celery broker error: {e}")
            
            # Check registered tasks
            tasks = list(celery_app.tasks.keys())
            celery_tasks = [t for t in tasks if t.startswith('tasks.')]
            print(f"  ✓ Registered tasks: {len(celery_tasks)}")
            
            if 'tasks.collect_rss_feeds' not in tasks:
                self.warnings.append("collect_rss_feeds task not registered")
            if 'tasks.process_articles' not in tasks:
                self.warnings.append("process_articles task not registered")
            if 'tasks.cleanup_old_articles' not in tasks:
                self.warnings.append("cleanup_old_articles task not registered")
        except Exception as e:
            self.issues.append(f"Celery error: {e}")
    
    def check_api(self):
        """Check API connectivity"""
        print("\nChecking API...")
        
        try:
            import requests
            
            try:
                response = requests.get('http://localhost:8000/health', timeout=2)
                if response.status_code == 200:
                    print("  ✓ API is running")
                else:
                    self.warnings.append(f"API returned status {response.status_code}")
            except requests.exceptions.ConnectionError:
                self.warnings.append("API is not running. Start with: python main.py")
            except Exception as e:
                self.warnings.append(f"API check error: {e}")
        except Exception as e:
            self.issues.append(f"API check failed: {e}")
    
    def check_sources(self):
        """Check news sources health"""
        print("\nChecking News Sources...")
        
        try:
            from database import get_session
            from models import NewsSource
            from datetime import datetime, timedelta
            
            db = get_session()
            sources = db.query(NewsSource).all()
            
            if not sources:
                self.warnings.append("No news sources configured")
                db.close()
                return
            
            active_sources = [s for s in sources if s.is_active]
            print(f"  ✓ Active sources: {len(active_sources)}/{len(sources)}")
            
            # Check for stale sources
            cutoff = datetime.utcnow() - timedelta(hours=24)
            stale_sources = [s for s in active_sources if not s.last_success or s.last_success < cutoff]
            
            if stale_sources:
                self.warnings.append(f"Stale sources (no success in 24h): {len(stale_sources)}")
                for source in stale_sources:
                    print(f"    - {source.name}: {source.error_count} errors")
            
            # Check error rates
            high_error_sources = [s for s in active_sources if s.error_count > 5]
            if high_error_sources:
                self.warnings.append(f"Sources with high error count: {len(high_error_sources)}")
            
            db.close()
        except Exception as e:
            self.issues.append(f"Source check error: {e}")
    
    def check_articles(self):
        """Check article collection and processing"""
        print("\nChecking Article Pipeline...")
        
        try:
            from database import get_session
            from models import NewsArticle
            from datetime import datetime, timedelta
            
            db = get_session()
            
            # Check recent articles
            cutoff = datetime.utcnow() - timedelta(hours=1)
            recent = db.query(NewsArticle).filter(NewsArticle.collected_at >= cutoff).count()
            
            print(f"  ✓ Articles collected in last hour: {recent}")
            
            if recent == 0:
                self.warnings.append("No articles collected in last hour. Check RSS feeds and Celery worker")
            
            # Check processing queue
            unprocessed = db.query(NewsArticle).filter(NewsArticle.processed == False).count()
            if unprocessed > 100:
                self.warnings.append(f"Large processing queue: {unprocessed} unprocessed articles")
            
            # Check for duplicates
            from models import DuplicateRecord
            duplicates = db.query(DuplicateRecord).count()
            print(f"  ✓ Duplicate records: {duplicates}")
            
            db.close()
        except Exception as e:
            self.issues.append(f"Article check error: {e}")
    
    def print_report(self):
        """Print diagnostic report"""
        print("\n" + "="*60)
        print("Diagnostic Report")
        print("="*60)
        
        if self.issues:
            print("\n❌ CRITICAL ISSUES:")
            for issue in self.issues:
                print(f"  • {issue}")
        
        if self.warnings:
            print("\n⚠ WARNINGS:")
            for warning in self.warnings:
                print(f"  • {warning}")
        
        if not self.issues and not self.warnings:
            print("\n✓ All systems operational!")
        
        print("\n" + "="*60)
        print("Recommended Actions:")
        print("="*60)
        
        if not self.issues and not self.warnings:
            print("✓ System is healthy. No action needed.")
        else:
            if "No news sources configured" in self.warnings:
                print("1. Initialize system: python init_system.py")
            
            if "API is not running" in self.warnings:
                print("2. Start API: python main.py")
            
            if "No articles collected" in self.warnings:
                print("3. Start Celery worker: celery -A tasks worker --loglevel=info")
                print("4. Start Celery beat: celery -A tasks beat --loglevel=info")
            
            if any("Database" in issue for issue in self.issues):
                print("5. Check PostgreSQL is running and credentials are correct in .env")
            
            if any("Redis" in issue for issue in self.issues):
                print("6. Check Redis is running on the configured host/port")

def main():
    diagnostics = Diagnostics()
    diagnostics.check_all()
    
    return 0 if not diagnostics.issues else 1

if __name__ == "__main__":
    sys.exit(main())
