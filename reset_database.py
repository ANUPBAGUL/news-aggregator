#!/usr/bin/env python3
"""Reset database - truncate all tables"""

from database import engine
from sqlalchemy import text

print("[*] Resetting database...\n")

with engine.connect() as conn:
    tables = [
        'duplicate_records',
        'source_health',
        'news_articles',
        'news_sources'
    ]
    
    for table in tables:
        try:
            conn.execute(text(f"TRUNCATE TABLE {table} CASCADE"))
            conn.commit()
            print(f"[OK] Truncated: {table}")
        except Exception as e:
            print(f"[SKIP] {table}: {str(e)}")

print("\n[*] Database reset complete")
print("[*] Ready for fresh data collection")
