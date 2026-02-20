#!/usr/bin/env python
import redis
from config import settings

print("Clearing Celery queues...")

r_broker = redis.Redis.from_url(settings.CELERY_BROKER_URL)
r_backend = redis.Redis.from_url(settings.CELERY_RESULT_BACKEND)

# Clear broker queue
keys = r_broker.keys('*')
if keys:
    r_broker.delete(*keys)
    print(f"Cleared {len(keys)} keys from broker")

# Clear result backend
keys = r_backend.keys('*')
if keys:
    r_backend.delete(*keys)
    print(f"Cleared {len(keys)} keys from result backend")

print("Done!")
