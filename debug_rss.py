#!/usr/bin/env python
"""
Debug script to test RSS collection
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from collectors.rss_collector import RSSCollector
from database import get_session
from models import NewsSource
from logger import setup_logging, logger

def test_rss_collection():
    setup_logging()
    
    print("\n" + "="*70)
    print("  RSS COLLECTION DEBUG")
    print("="*70 + "\n")
    
    db = get_session()
    
    # Get active RSS sources
    sources = db.query(NewsSource).filter(
        NewsSource.type == "rss",
        NewsSource.is_active == True
    ).all()
    
    print(f"[*] Found {len(sources)} active RSS sources\n")
    
    collector = RSSCollector()
    
    for source in sources:
        print(f"[*] Testing: {source.name}")
        print(f"    URL: {source.url}")
        
        try:
            # Fetch feed
            result = collector.fetch_feed(source.url)
            print(f"    Status: {result['status']}")
            
            if result['status'] == 'success':
                feed = result['feed']
                entries = feed.get('entries', [])
                print(f"    Entries found: {len(entries)}")
                
                if entries:
                    # Parse first entry
                    articles = collector.parse_entries(feed, source.id)
                    print(f"    Articles parsed: {len(articles)}")
                    
                    if articles:
                        article = articles[0]
                        print(f"    Sample article:")
                        print(f"      Title: {article['title'][:80]}")
                        print(f"      Symbols: {article['symbols']}")
                        print(f"      URL: {article['url'][:80]}")
            else:
                print(f"    Error: {result.get('error')}")
        
        except Exception as e:
            print(f"    ERROR: {str(e)}")
            import traceback
            traceback.print_exc()
        
        print()
    
    db.close()
    print("="*70 + "\n")

if __name__ == "__main__":
    test_rss_collection()
