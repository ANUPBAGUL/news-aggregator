#!/usr/bin/env python
"""
Production Setup - Configure PostgreSQL and start full system
"""

import subprocess
import sys
import os

def run_cmd(cmd, description):
    """Run command and report status"""
    print(f"\n[*] {description}...")
    result = subprocess.run(cmd, shell=True, cwd="d:\\Projects\\News agreegator")
    return result.returncode == 0

def main():
    print("\n" + "="*70)
    print("NEWS AGGREGATOR - PRODUCTION SETUP")
    print("="*70)
    
    print("\n[STEP 1] Check PostgreSQL Installation")
    print("  PostgreSQL must be installed and running on localhost:5432")
    print("  Download from: https://www.postgresql.org/download/windows/")
    
    print("\n[STEP 2] Create Database User and Database")
    print("\n  Run these commands in PostgreSQL:")
    print("  ─" * 35)
    print("  psql -U postgres")
    print("  CREATE USER news_user WITH PASSWORD 'news_password';")
    print("  CREATE DATABASE news_aggregator OWNER news_user;")
    print("  GRANT ALL PRIVILEGES ON DATABASE news_aggregator TO news_user;")
    print("  \\q")
    print("  ─" * 35)
    
    input("\n  Press Enter after creating the database...")
    
    print("\n[STEP 3] Check Redis Installation")
    print("  Redis must be installed and running on localhost:6379")
    print("  Download from: https://github.com/microsoftarchive/redis/releases")
    print("  Or use: choco install redis-64")
    
    input("\n  Press Enter after Redis is running...")
    
    print("\n[STEP 4] Install Dependencies")
    if not run_cmd(
        "pip install -r requirements.txt",
        "Installing Python dependencies"
    ):
        print("  [!] Failed to install dependencies")
        return False
    
    print("\n[STEP 5] Initialize Database")
    if not run_cmd(
        "python startup.py",
        "Initializing database and seeding sources"
    ):
        print("  [!] Failed to initialize database")
        print("  Check PostgreSQL is running and database exists")
        return False
    
    print("\n" + "="*70)
    print("PRODUCTION SETUP COMPLETE!")
    print("="*70)
    
    print("\n[NEXT] Start the services in separate terminals:\n")
    
    print("Terminal 1 - API Server:")
    print("  cd \"d:\\Projects\\News agreegator\"")
    print("  python main.py")
    print("  (API will be at http://localhost:8000)\n")
    
    print("Terminal 2 - Celery Worker:")
    print("  cd \"d:\\Projects\\News agreegator\"")
    print("  celery -A tasks worker --loglevel=info\n")
    
    print("Terminal 3 - Celery Beat (Scheduler):")
    print("  cd \"d:\\Projects\\News agreegator\"")
    print("  celery -A tasks beat --loglevel=info\n")
    
    print("Terminal 4 - Test (Optional):")
    print("  cd \"d:\\Projects\\News agreegator\"")
    print("  python test_api.py\n")
    
    print("="*70)
    print("\nProduction system is ready to start!")
    print("="*70 + "\n")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
