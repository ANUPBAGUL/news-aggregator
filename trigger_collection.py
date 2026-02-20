#!/usr/bin/env python3
"""Manually trigger RSS collection task"""

from tasks import collect_rss_feeds
from database import get_session
from models import NewsArticle

print("[*] Triggering RSS collection task...\n")

# Call the task directly
result = collect_rss_feeds()
print(f"[*] Task result: {result}\n")

# Check database
db = get_session()
count = db.query(NewsArticle).count()
print(f"[*] Total articles in database: {count}")

articles = db.query(NewsArticle).limit(5).all()
for article in articles:
    print(f"  - {article.title[:60]}... (symbols: {article.symbols})")

db.close()
