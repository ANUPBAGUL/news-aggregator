from database import engine, get_session
from models import Base, NewsSource
from config import settings
from logger import logger
import psycopg2

def init_database():
    """Initialize database schema"""
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database schema created")
    except Exception as e:
        if "password authentication failed" in str(e):
            print("Attempting to create schema with postgres user...")
            conn = psycopg2.connect(host='localhost', port=5432, user='postgres', password='admin')
            conn.autocommit = True
            cur = conn.cursor()
            cur.execute("CREATE SCHEMA IF NOT EXISTS public")
            conn.close()
            Base.metadata.create_all(bind=engine)
            logger.info("Database schema created")
        else:
            raise

def seed_sources():
    """Seed initial news sources"""
    db = get_session()
    
    # Check if sources already exist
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
    init_database()
    seed_sources()
