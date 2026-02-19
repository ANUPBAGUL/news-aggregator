from prometheus_client import Counter, Histogram, Gauge
import time
from functools import wraps
from logger import logger

# Metrics
articles_collected = Counter(
    'articles_collected_total',
    'Total articles collected',
    ['source']
)

articles_processed = Counter(
    'articles_processed_total',
    'Total articles processed'
)

articles_deduplicated = Counter(
    'articles_deduplicated_total',
    'Total duplicate articles detected'
)

collection_errors = Counter(
    'collection_errors_total',
    'Total collection errors',
    ['source']
)

collection_duration = Histogram(
    'collection_duration_seconds',
    'Time taken to collect articles',
    ['source']
)

processing_duration = Histogram(
    'processing_duration_seconds',
    'Time taken to process articles'
)

active_sources = Gauge(
    'active_sources',
    'Number of active sources'
)

articles_in_queue = Gauge(
    'articles_in_queue',
    'Number of unprocessed articles'
)

def track_collection(source_name: str):
    """Decorator to track collection metrics"""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                result = await func(*args, **kwargs)
                duration = time.time() - start_time
                collection_duration.labels(source=source_name).observe(duration)
                articles_collected.labels(source=source_name).inc(
                    result.get('count', 0)
                )
                return result
            except Exception as e:
                collection_errors.labels(source=source_name).inc()
                logger.error(f"Collection failed", source=source_name, error=str(e))
                raise
        return wrapper
    return decorator

def track_processing(func):
    """Decorator to track processing metrics"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        try:
            result = func(*args, **kwargs)
            duration = time.time() - start_time
            processing_duration.observe(duration)
            articles_processed.inc()
            return result
        except Exception as e:
            logger.error(f"Processing failed", error=str(e))
            raise
    return wrapper
