#!/usr/bin/env python3
"""Reinitialize news sources"""

from database import get_session
from models import NewsSource
from config import settings

db = get_session()

print("[*] Initializing news sources...\n")

for feed in settings.RSS_FEEDS:
    source = NewsSource(
        name=feed['name'],
        type='rss',
        url=feed['url'],
        is_active=True,
        error_count=0
    )
    db.add(source)
    print(f"[OK] Added: {feed['name']}")

db.commit()
db.close()

print("\n[*] Sources initialized")
