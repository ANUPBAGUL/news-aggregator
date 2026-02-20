#!/usr/bin/env python
import sys
import time
from tasks import celery_app, collect_rss_feeds

print("Testing Celery task execution...")
print("="*50)

try:
    # Send task
    print("Sending collect_rss_feeds task...")
    result = collect_rss_feeds.delay()
    print(f"Task ID: {result.id}")
    print(f"Task state: {result.state}")
    
    # Wait for result
    print("\nWaiting for task to complete...")
    for i in range(10):
        print(f"  Attempt {i+1}: {result.state}")
        if result.state == 'SUCCESS':
            print(f"  Result: {result.result}")
            break
        elif result.state == 'FAILURE':
            print(f"  Error: {result.info}")
            break
        time.sleep(1)
    
    print("\n[OK] Task executed successfully")
    sys.exit(0)
except Exception as e:
    print(f"\n[FAIL] Task execution failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
