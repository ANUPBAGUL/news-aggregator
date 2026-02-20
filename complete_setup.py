#!/usr/bin/env python
"""
Complete Production Setup Script
Automates PostgreSQL database creation, Redis verification, and system initialization
"""

import subprocess
import sys
import os
import time
from pathlib import Path

# Add project to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from logger import setup_logging, logger

def run_command(cmd, description, shell=False):
    """Run a command and return success status"""
    try:
        logger.info(f"Running: {description}")
        result = subprocess.run(cmd, shell=shell, capture_output=True, text=True, timeout=30)
        if result.returncode == 0:
            logger.info(f"✓ {description}")
            return True
        else:
            logger.error(f"✗ {description}: {result.stderr}")
            return False
    except subprocess.TimeoutExpired:
        logger.error(f"✗ {description}: Timeout")
        return False
    except Exception as e:
        logger.error(f"✗ {description}: {str(e)}")
        return False

def check_postgres():
    """Check if PostgreSQL is installed and running"""
    logger.info("\n=== Checking PostgreSQL ===")
    
    # Try to connect to PostgreSQL
    cmd = ['psql', '-U', 'postgres', '-c', 'SELECT 1']
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
    
    if result.returncode == 0:
        logger.info("✓ PostgreSQL is running")
        return True
    else:
        logger.error("✗ PostgreSQL is not running or not found")
        logger.info("Please start PostgreSQL service and try again")
        return False

def check_redis():
    """Check if Redis is running"""
    logger.info("\n=== Checking Redis ===")
    
    cmd = ['redis-cli', 'ping']
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
    
    if result.returncode == 0 and 'PONG' in result.stdout:
        logger.info("✓ Redis is running")
        return True
    else:
        logger.error("✗ Redis is not running")
        logger.info("Please start Redis service and try again")
        return False

def create_database():
    """Create PostgreSQL database and user"""
    logger.info("\n=== Creating Database ===")
    
    # Check if database exists
    cmd = ['psql', '-U', 'postgres', '-lqt']
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
    
    if 'news_aggregator' in result.stdout:
        logger.info("✓ Database 'news_aggregator' already exists")
        return True
    
    # Create user
    create_user_sql = "CREATE USER news_user WITH PASSWORD 'news_password';"
    cmd = ['psql', '-U', 'postgres', '-c', create_user_sql]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
    
    if result.returncode != 0 and 'already exists' not in result.stderr:
        logger.error(f"Failed to create user: {result.stderr}")
        return False
    
    logger.info("✓ User 'news_user' created/exists")
    
    # Create database
    create_db_sql = "CREATE DATABASE news_aggregator OWNER news_user;"
    cmd = ['psql', '-U', 'postgres', '-c', create_db_sql]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
    
    if result.returncode != 0 and 'already exists' not in result.stderr:
        logger.error(f"Failed to create database: {result.stderr}")
        return False
    
    logger.info("✓ Database 'news_aggregator' created/exists")
    
    # Grant privileges
    grant_sql = "GRANT ALL PRIVILEGES ON DATABASE news_aggregator TO news_user;"
    cmd = ['psql', '-U', 'postgres', '-c', grant_sql]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
    
    if result.returncode == 0:
        logger.info("✓ Privileges granted")
        return True
    else:
        logger.error(f"Failed to grant privileges: {result.stderr}")
        return False

def verify_database():
    """Verify database connection"""
    logger.info("\n=== Verifying Database Connection ===")
    
    cmd = ['psql', '-U', 'news_user', '-d', 'news_aggregator', '-c', 'SELECT 1']
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
    
    if result.returncode == 0:
        logger.info("✓ Database connection verified")
        return True
    else:
        logger.error(f"✗ Database connection failed: {result.stderr}")
        return False

def install_dependencies():
    """Install Python dependencies"""
    logger.info("\n=== Installing Dependencies ===")
    
    cmd = [sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt']
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    
    if result.returncode == 0:
        logger.info("✓ Dependencies installed")
        return True
    else:
        logger.error(f"✗ Failed to install dependencies: {result.stderr}")
        return False

def download_spacy_model():
    """Download spaCy English model"""
    logger.info("\n=== Downloading spaCy Model ===")
    
    cmd = [sys.executable, '-m', 'spacy', 'download', 'en_core_web_sm']
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    
    if result.returncode == 0:
        logger.info("✓ spaCy model downloaded")
        return True
    else:
        logger.warning(f"⚠ spaCy model download may have issues: {result.stderr}")
        return False

def initialize_database():
    """Initialize database schema"""
    logger.info("\n=== Initializing Database Schema ===")
    
    try:
        from database import init_db
        init_db()
        logger.info("✓ Database schema created")
        return True
    except Exception as e:
        logger.error(f"✗ Failed to initialize database: {str(e)}")
        return False

def seed_sources():
    """Seed initial news sources"""
    logger.info("\n=== Seeding News Sources ===")
    
    try:
        from database import get_session
        from models import NewsSource
        
        db = get_session()
        existing = db.query(NewsSource).count()
        
        if existing > 0:
            logger.info(f"✓ {existing} news sources already exist")
            db.close()
            return True
        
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
        logger.info(f"✓ Seeded {len(sources)} news sources")
        db.close()
        return True
    except Exception as e:
        logger.error(f"✗ Failed to seed sources: {str(e)}")
        return False

def main():
    """Execute complete setup"""
    setup_logging()
    
    logger.info("=" * 60)
    logger.info("NEWS AGGREGATOR - PRODUCTION SETUP")
    logger.info("=" * 60)
    
    # Change to project directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    # Step 1: Check prerequisites
    if not check_postgres():
        logger.error("\n✗ PostgreSQL is required. Please install and start PostgreSQL.")
        return False
    
    if not check_redis():
        logger.error("\n✗ Redis is required. Please install and start Redis.")
        return False
    
    # Step 2: Create database
    if not create_database():
        logger.error("\n✗ Failed to create database")
        return False
    
    # Step 3: Verify database
    if not verify_database():
        logger.error("\n✗ Failed to verify database connection")
        return False
    
    # Step 4: Install dependencies
    if not install_dependencies():
        logger.error("\n✗ Failed to install dependencies")
        return False
    
    # Step 5: Download spaCy model
    download_spacy_model()
    
    # Step 6: Initialize database schema
    if not initialize_database():
        logger.error("\n✗ Failed to initialize database schema")
        return False
    
    # Step 7: Seed sources
    if not seed_sources():
        logger.error("\n✗ Failed to seed news sources")
        return False
    
    # Success
    logger.info("\n" + "=" * 60)
    logger.info("✓ SETUP COMPLETE!")
    logger.info("=" * 60)
    logger.info("\nNext steps:")
    logger.info("1. Open Terminal 1: python main.py")
    logger.info("2. Open Terminal 2: celery -A tasks worker --loglevel=info")
    logger.info("3. Open Terminal 3: celery -A tasks beat --loglevel=info")
    logger.info("\nTest the system:")
    logger.info("  curl http://localhost:8000/health")
    logger.info("  curl http://localhost:8000/sources")
    logger.info("\nAPI Documentation:")
    logger.info("  http://localhost:8000/docs")
    logger.info("=" * 60)
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        logger.info("\n✗ Setup cancelled by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"✗ Setup failed: {str(e)}")
        sys.exit(1)
