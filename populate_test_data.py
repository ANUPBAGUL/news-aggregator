#!/usr/bin/env python
"""
Populate database with sample news articles for testing
"""

import sys
import os
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import get_session
from models import NewsArticle, NewsSource
from logger import setup_logging, logger

def populate_test_data():
    """Add sample articles to database"""
    setup_logging()
    
    db = get_session()
    
    # Get or create a source
    source = db.query(NewsSource).first()
    if not source:
        logger.error("No news sources found. Run startup.py first.")
        db.close()
        return False
    
    # Sample articles
    articles = [
        {
            "source_id": source.id,
            "title": "Reliance Industries Q3 earnings beat estimates",
            "content": "Reliance Industries reported strong Q3 earnings, beating analyst expectations with revenue growth of 15%.",
            "url": "https://example.com/reliance-q3",
            "published_at": datetime.utcnow() - timedelta(hours=2),
            "symbols": ["RELIANCE"],
            "relevance_score": 0.92,
            "sentiment": "positive",
            "impact_level": "high",
            "category": "stock",
            "market_impact": "bullish",
            "event_type": "earnings",
            "sector": "ENERGY",
            "is_critical": False,
            "impact_score": 0.85,
            "processed": True,
            "archived": False
        },
        {
            "source_id": source.id,
            "title": "TCS announces new AI initiative",
            "content": "Tata Consultancy Services launches new AI-powered solutions for enterprise clients.",
            "url": "https://example.com/tcs-ai",
            "published_at": datetime.utcnow() - timedelta(hours=4),
            "symbols": ["TCS"],
            "relevance_score": 0.88,
            "sentiment": "positive",
            "impact_level": "high",
            "category": "stock",
            "market_impact": "bullish",
            "event_type": "product_launch",
            "sector": "IT",
            "is_critical": False,
            "impact_score": 0.80,
            "processed": True,
            "archived": False
        },
        {
            "source_id": source.id,
            "title": "RBI raises interest rates by 25 bps",
            "content": "Reserve Bank of India increases repo rate to combat inflation.",
            "url": "https://example.com/rbi-rate",
            "published_at": datetime.utcnow() - timedelta(hours=6),
            "symbols": ["NIFTY", "SENSEX"],
            "relevance_score": 0.95,
            "sentiment": "neutral",
            "impact_level": "high",
            "category": "market",
            "market_impact": "bearish",
            "event_type": "policy",
            "sector": None,
            "is_critical": True,
            "impact_score": 0.90,
            "processed": True,
            "archived": False
        },
        {
            "source_id": source.id,
            "title": "HDFC Bank Q3 profit rises 20%",
            "content": "HDFC Bank reports strong Q3 results with 20% YoY profit growth.",
            "url": "https://example.com/hdfc-q3",
            "published_at": datetime.utcnow() - timedelta(hours=8),
            "symbols": ["HDFCBANK"],
            "relevance_score": 0.90,
            "sentiment": "positive",
            "impact_level": "high",
            "category": "stock",
            "market_impact": "bullish",
            "event_type": "earnings",
            "sector": "FINANCE",
            "is_critical": False,
            "impact_score": 0.82,
            "processed": True,
            "archived": False
        },
        {
            "source_id": source.id,
            "title": "Infosys wins major contract",
            "content": "Infosys secures a $500M contract from a Fortune 500 company.",
            "url": "https://example.com/infosys-contract",
            "published_at": datetime.utcnow() - timedelta(hours=10),
            "symbols": ["INFY"],
            "relevance_score": 0.85,
            "sentiment": "positive",
            "impact_level": "medium",
            "category": "stock",
            "market_impact": "bullish",
            "event_type": "business_update",
            "sector": "IT",
            "is_critical": False,
            "impact_score": 0.75,
            "processed": True,
            "archived": False
        }
    ]
    
    # Add articles
    for article_data in articles:
        article = NewsArticle(**article_data)
        db.add(article)
    
    db.commit()
    logger.info(f"Added {len(articles)} test articles")
    db.close()
    return True

if __name__ == "__main__":
    try:
        success = populate_test_data()
        if success:
            print("\n[OK] Test data populated successfully!")
            print("\nNow test:")
            print("  curl http://localhost:8000/news/RELIANCE?limit=5")
            print("  curl http://localhost:8000/news/trending")
            print("  curl http://localhost:8000/news/alerts/critical")
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"[X] Failed: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
