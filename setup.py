#!/usr/bin/env python
"""
Production Setup - PostgreSQL 18 Port 5433
Postgres password: admin
"""

import subprocess
import sys
import os
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def run_psql(sql, user="postgres", db=None, password="admin"):
    """Run PostgreSQL command"""
    env = os.environ.copy()
    env['PGPASSWORD'] = password
    
    psql_path = "E:\\posgres\\bin\\psql.exe"
    cmd = [psql_path, "-U", user, "-h", "localhost", "-p", "5433"]
    if db:
        cmd.extend(["-d", db])
    cmd.extend(["-c", sql])
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=10, env=env)
        return result.returncode == 0, result.stdout, result.stderr
    except Exception as e:
        return False, "", str(e)

def main():
    print("\n" + "="*70)
    print("  NEWS AGGREGATOR - PRODUCTION SETUP")
    print("="*70)
    
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    # Step 1: Test connection
    print("\n[Step 1] Testing PostgreSQL Connection")
    print("-"*70)
    
    success, _, err = run_psql("SELECT 1", user="postgres", password="admin")
    if not success:
        print(f"[X] PostgreSQL connection failed: {err}")
        return False
    print("[OK] PostgreSQL connection successful")
    
    # Step 2: Create user and database
    print("\n[Step 2] Creating Database User and Database")
    print("-"*70)
    
    success, _, err = run_psql("CREATE USER news_user WITH PASSWORD 'news_password';", user="postgres", password="admin")
    if success or "already exists" in err:
        print("[OK] User 'news_user' created/exists")
    else:
        print(f"[X] Failed to create user: {err}")
        return False
    
    success, _, err = run_psql("CREATE DATABASE news_aggregator OWNER news_user;", user="postgres", password="admin")
    if success or "already exists" in err:
        print("[OK] Database 'news_aggregator' created/exists")
    else:
        print(f"[X] Failed to create database: {err}")
        return False
    
    success, _, err = run_psql("GRANT ALL PRIVILEGES ON DATABASE news_aggregator TO news_user;", user="postgres", password="admin")
    if success:
        print("[OK] Privileges granted")
    
    # Verify with news_user
    success, _, err = run_psql("SELECT 1", user="news_user", db="news_aggregator", password="news_password")
    if success:
        print("[OK] Database connection verified")
    else:
        print(f"[X] Database connection failed: {err}")
        return False
    
    # Step 3: Start Redis
    print("\n[Step 3] Starting Redis")
    print("-"*70)
    
    redis_path = "E:\\Redis-x64-3.0.504\\redis-server.exe"
    try:
        result = subprocess.run(["redis-cli", "ping"], capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            print("[OK] Redis is already running")
        else:
            if os.path.exists(redis_path):
                subprocess.Popen([redis_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                time.sleep(2)
                result = subprocess.run(["redis-cli", "ping"], capture_output=True, text=True, timeout=5)
                if result.returncode == 0:
                    print("[OK] Redis started")
                else:
                    print("[!] Redis may not have started")
            else:
                print(f"[!] Redis not found at {redis_path}")
    except:
        print("[!] Could not verify Redis")
    
    # Step 4: Install dependencies
    print("\n[Step 4] Installing Python Dependencies")
    print("-"*70)
    
    result = subprocess.run(
        [sys.executable, "-m", "pip", "install", "-r", "requirements.txt"],
        capture_output=True,
        text=True,
        timeout=120
    )
    if result.returncode == 0:
        print("[OK] Dependencies installed")
    else:
        print(f"[X] Failed to install dependencies")
        return False
    
    # Step 5: Download spaCy model
    print("\n[Step 5] Downloading spaCy Model")
    print("-"*70)
    
    result = subprocess.run(
        [sys.executable, "-m", "spacy", "download", "en_core_web_sm"],
        capture_output=True,
        text=True,
        timeout=120
    )
    if result.returncode == 0:
        print("[OK] spaCy model downloaded")
    else:
        print("[!] spaCy model download may have issues (non-critical)")
    
    # Step 6: Initialize database
    print("\n[Step 6] Initializing Database Schema")
    print("-"*70)
    
    try:
        from database import init_db
        from logger import setup_logging
        
        setup_logging()
        init_db()
        print("[OK] Database schema created")
    except Exception as e:
        print(f"[X] Failed to initialize database: {str(e)}")
        return False
    
    # Step 7: Seed sources
    print("\n[Step 7] Seeding News Sources")
    print("-"*70)
    
    try:
        from database import get_session
        from models import NewsSource
        
        db = get_session()
        existing = db.query(NewsSource).count()
        
        if existing > 0:
            print(f"[OK] {existing} news sources already exist")
        else:
            sources = [
                {
                    "name": "Economic Times",
                    "type": "rss",
                    "url": "https://economictimes.indiatimes.com/markets/rssfeeds/1977021501.cms",
                    "config": {"priority": 1}
                },
                {
                    "name": "Business Standard",
                    "type": "rss",
                    "url": "https://www.business-standard.com/rss/markets-106.rss",
                    "config": {"priority": 1}
                },
                {
                    "name": "Mint",
                    "type": "rss",
                    "url": "https://www.livemint.com/rss/markets",
                    "config": {"priority": 1}
                },
                {
                    "name": "MoneyControl",
                    "type": "rss",
                    "url": "https://www.moneycontrol.com/rss/business.xml",
                    "config": {"priority": 1}
                },
            ]
            
            for source_data in sources:
                source = NewsSource(**source_data)
                db.add(source)
            
            db.commit()
            print(f"[OK] Seeded {len(sources)} news sources")
        
        db.close()
    except Exception as e:
        print(f"[X] Failed to seed sources: {str(e)}")
        return False
    
    # Success
    print("\n" + "="*70)
    print("  SETUP COMPLETE!")
    print("="*70)
    
    print("""
NEXT STEPS - Open 4 separate Command Prompt windows:

Terminal 1 - API Server:
  cd "d:\\Projects\\News agreegator"
  python main.py

Terminal 2 - Celery Worker:
  cd "d:\\Projects\\News agreegator"
  celery -A tasks worker --loglevel=info

Terminal 3 - Celery Beat (Scheduler):
  cd "d:\\Projects\\News agreegator"
  celery -A tasks beat --loglevel=info

Terminal 4 - Monitor (Optional):
  cd "d:\\Projects\\News agreegator"
  celery -A tasks events

---

TEST THE SYSTEM:

  curl http://localhost:8000/health
  curl http://localhost:8000/sources
  curl http://localhost:8000/news/RELIANCE?limit=5

---

API DOCUMENTATION:
  http://localhost:8000/docs

Status: READY FOR PRODUCTION
""")
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n[X] Setup cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n[X] Setup failed: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
