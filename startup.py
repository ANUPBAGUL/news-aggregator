#!/usr/bin/env python
"""
Startup script for News Aggregator System
Initializes database and seeds initial data
"""

import sys
import os

# Add project to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import init_db, get_session
from models import NewsSource
from logger import setup_logging, logger

def init_database():
    """Initialize database schema"""
    setup_logging()
    logger.info("Initializing database...")
    init_db()
    logger.info("Database schema created")

def seed_sources():
    """Seed initial news sources"""
    db = get_session()
    
    existing = db.query(NewsSource).count()
    if existing > 0:
        logger.info("Sources already seeded")
        db.close()
        return
    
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
    logger.info(f"Seeded {len(sources)} news sources")
    db.close()

if __name__ == "__main__":
    try:
        init_database()
        seed_sources()
        logger.info("System initialization complete!")
    except Exception as e:
        logger.error(f"Initialization failed", error=str(e))
        sys.exit(1)
