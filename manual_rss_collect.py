#!/usr/bin/env python3
"""Manually trigger RSS collection"""

import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from database import get_session
from models import NewsArticle, NewsSource
from collectors.rss_collector import RSSCollector
from datetime import datetime
from logger import logger

db = get_session()

print("[*] Starting manual RSS collection...\n")

collector = RSSCollector()

sources = db.query(NewsSource).filter(
    NewsSource.type == "rss",
    NewsSource.is_active == True
).all()

total_collected = 0
for source in sources:
    print(f"[*] Collecting from: {source.name}")
    try:
        result = collector.fetch_feed(source.url)
        if result["status"] == "success":
            articles = collector.parse_entries(result["feed"], source.id)
            
            saved_count = 0
            for article_data in articles:
                try:
                    existing = db.query(NewsArticle).filter(
                        NewsArticle.url == article_data["url"]
                    ).first()
                    
                    if not existing:
                        article = NewsArticle(**article_data)
                        db.add(article)
                        saved_count += 1
                except Exception as e:
                    logger.warning(f"Failed to save article", error=str(e))
            
            db.commit()
            total_collected += saved_count
            print(f"    [OK] Parsed: {len(articles)}, Saved: {saved_count}")
            
            source.last_success = datetime.utcnow()
            source.error_count = 0
            db.commit()
        else:
            print(f"    [FAIL] {result.get('error', 'Unknown error')}")
    except Exception as e:
        print(f"    [ERROR] {str(e)}")
        source.error_count += 1
        db.commit()

print(f"\n[*] Total articles saved: {total_collected}")

# Show what was saved
print("\n[*] Recent articles in database:")
recent = db.query(NewsArticle).order_by(NewsArticle.collected_at.desc()).limit(10).all()
for article in recent:
    print(f"\n  Title: {article.title[:60]}...")
    print(f"  Symbols: {article.symbols}")
    print(f"  Source: {article.source.name}")

db.close()
