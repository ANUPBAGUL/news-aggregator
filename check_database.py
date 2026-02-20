#!/usr/bin/env python3
"""Check database for collected articles"""

from database import get_session
from models import NewsArticle, NewsSource
from datetime import datetime, timedelta

db = get_session()

# Check sources
print("[*] News Sources:")
sources = db.query(NewsSource).all()
for source in sources:
    print(f"  - {source.name}: {source.url[:50]}... (active={source.is_active})")

print(f"\n[*] Total articles in database: {db.query(NewsArticle).count()}")

# Check recent articles
print("\n[*] Recent articles (last 1 hour):")
one_hour_ago = datetime.utcnow() - timedelta(hours=1)
recent = db.query(NewsArticle).filter(
    NewsArticle.collected_at >= one_hour_ago
).order_by(NewsArticle.collected_at.desc()).limit(10).all()

for article in recent:
    print(f"\n  Title: {article.title[:60]}...")
    print(f"  Symbols: {article.symbols}")
    print(f"  Processed: {article.processed}")
    print(f"  Collected: {article.collected_at}")

# Check unprocessed articles
unprocessed_count = db.query(NewsArticle).filter(
    NewsArticle.processed == False
).count()
print(f"\n[*] Unprocessed articles: {unprocessed_count}")

# Check by source
print("\n[*] Articles by source:")
for source in sources:
    count = db.query(NewsArticle).filter(
        NewsArticle.source_id == source.id
    ).count()
    print(f"  - {source.name}: {count} articles")

db.close()
