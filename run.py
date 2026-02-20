#!/usr/bin/env python
"""
Run script for News Aggregator System
Provides instructions for starting all services
"""

import sys
import os
import subprocess
import time

def print_banner():
    print("""
    ╔════════════════════════════════════════════════════════════╗
    ║         News Aggregator System - Startup Guide             ║
    ╚════════════════════════════════════════════════════════════╝
    """)

def check_prerequisites():
    """Check if all prerequisites are installed"""
    print("\n[1/5] Checking prerequisites...")
    
    try:
        import psycopg2
        print("  ✓ PostgreSQL driver installed")
    except ImportError:
        print("  ✗ PostgreSQL driver not found. Run: pip install psycopg2-binary")
        return False
    
    try:
        import redis
        print("  ✓ Redis client installed")
    except ImportError:
        print("  ✗ Redis client not found. Run: pip install redis")
        return False
    
    try:
        import celery
        print("  ✓ Celery installed")
    except ImportError:
        print("  ✗ Celery not found. Run: pip install celery")
        return False
    
    return True

def check_services():
    """Check if PostgreSQL and Redis are running"""
    print("\n[2/5] Checking services...")
    
    try:
        import psycopg2
        conn = psycopg2.connect(
            host="localhost",
            user="news_user",
            password="news_password",
            database="news_aggregator"
        )
        conn.close()
        print("  ✓ PostgreSQL is running")
    except Exception as e:
        print(f"  ✗ PostgreSQL connection failed: {e}")
        print("    Make sure PostgreSQL is running and database 'news_aggregator' exists")
        return False
    
    try:
        import redis
        r = redis.Redis(host='localhost', port=6379, db=0)
        r.ping()
        print("  ✓ Redis is running")
    except Exception as e:
        print(f"  ✗ Redis connection failed: {e}")
        print("    Make sure Redis is running on localhost:6379")
        return False
    
    return True

def initialize_database():
    """Initialize database"""
    print("\n[3/5] Initializing database...")
    
    try:
        from startup import init_database, seed_sources
        init_database()
        seed_sources()
        print("  ✓ Database initialized and seeded")
        return True
    except Exception as e:
        print(f"  ✗ Database initialization failed: {e}")
        return False

def print_startup_instructions():
    """Print instructions for starting services"""
    print("\n[4/5] System ready to start!")
    print("\n" + "="*60)
    print("STARTUP INSTRUCTIONS")
    print("="*60)
    
    print("\nOpen 4 terminal windows and run these commands:\n")
    
    print("Terminal 1 - FastAPI Server:")
    print("  python main.py")
    print("  (API will be available at http://localhost:8000)")
    print("  (Docs at http://localhost:8000/docs)\n")
    
    print("Terminal 2 - Celery Worker:")
    print("  celery -A tasks worker --loglevel=info\n")
    
    print("Terminal 3 - Celery Beat (Scheduler):")
    print("  celery -A tasks beat --loglevel=info\n")
    
    print("Terminal 4 - Monitor (Optional):")
    print("  celery -A tasks events\n")
    
    print("="*60)
    print("QUICK TEST")
    print("="*60)
    print("\nOnce all services are running, test with:")
    print("  curl http://localhost:8000/health")
    print("  curl http://localhost:8000/sources")
    print("  curl http://localhost:8000/news/RELIANCE?limit=5\n")

def print_docker_alternative():
    """Print Docker alternative"""
    print("\n[5/5] Docker Alternative")
    print("="*60)
    print("\nIf you prefer Docker, run:")
    print("  docker-compose up -d\n")
    print("This will start:")
    print("  - PostgreSQL (port 5432)")
    print("  - Redis (port 6379)")
    print("  - FastAPI (port 8000)")
    print("  - Celery Worker")
    print("  - Celery Beat")
    print("  - Prometheus (port 9090)\n")

def main():
    print_banner()
    
    if not check_prerequisites():
        print("\n✗ Prerequisites check failed!")
        sys.exit(1)
    
    if not check_services():
        print("\n✗ Service check failed!")
        sys.exit(1)
    
    if not initialize_database():
        print("\n✗ Database initialization failed!")
        sys.exit(1)
    
    print_startup_instructions()
    print_docker_alternative()
    
    print("\n✓ System is ready to start!")
    print("\nFor more information, see README.md\n")

if __name__ == "__main__":
    main()
