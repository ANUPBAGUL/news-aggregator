# News Aggregator Service

Production-ready news aggregator for Indian stock market with multi-source data collection, intelligent deduplication, and real-time processing.

## Features

- **Multi-Source Collection**: RSS feeds, web scraping, and API integration
- **Intelligent Deduplication**: Content hashing + fuzzy matching
- **Real-Time Processing**: 5-minute intervals during market hours
- **Sentiment Analysis**: DistilBERT-based sentiment classification
- **Relevance Scoring**: ML-based article filtering
- **Circuit Breaker**: Fault tolerance for data sources
- **Comprehensive Monitoring**: Prometheus metrics and structured logging
- **WebSocket Support**: Real-time news updates
- **Auto-Cleanup**: 24-48 hour article retention

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    FastAPI Gateway                          │
│  GET /news/{symbol} | GET /news/trending | WebSocket /ws   │
└──────────────────────┬──────────────────────────────────────┘
                       │
        ┌──────────────┼──────────────┐
        │              │              │
   ┌────▼────┐  ┌─────▼─────┐  ┌────▼────┐
   │   RSS    │  │  Scraper  │  │   API   │
   │Collector │  │           │  │         │
   └────┬────┘  └─────┬─────┘  └────┬────┘
        │              │              │
        └──────────────┼──────────────┘
                       │
        ┌──────────────▼──────────────┐
        │  Content Processing Pipeline │
        │ - Deduplication             │
        │ - Symbol Extraction         │
        │ - Sentiment Analysis        │
        │ - Relevance Scoring         │
        └──────────────┬──────────────┘
                       │
        ┌──────────────▼──────────────┐
        │      PostgreSQL Database     │
        │  - Articles                 │
        │  - Sources                  │
        │  - Duplicates               │
        └─────────────────────────────┘
```

## Setup

### Prerequisites
- Python 3.11+
- PostgreSQL 15+
- Redis 7+
- Docker & Docker Compose (optional)

### Local Development

1. **Clone and setup virtual environment**
```bash
cd "d:\Projects\News agreegator"
python -m venv venv
venv\Scripts\activate
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

3. **Configure environment**
```bash
cp .env.example .env
# Edit .env with your database and Redis credentials
```

4. **Initialize database**
```bash
python migrate.py
```

5. **Start services**
```bash
# Terminal 1: API
python main.py

# Terminal 2: Celery Worker
celery -A tasks worker --loglevel=info

# Terminal 3: Celery Beat (Scheduler)
celery -A tasks beat --loglevel=info
```

### Docker Deployment

```bash
docker-compose up -d
```

This starts:
- PostgreSQL (port 5432)
- Redis (port 6379)
- FastAPI (port 8000)
- Celery Worker
- Celery Beat
- Prometheus (port 9090)

## API Endpoints

### Get News by Symbol
```bash
GET /news/{symbol}?limit=20&offset=0
```

Response:
```json
{
  "symbol": "RELIANCE",
  "count": 20,
  "articles": [
    {
      "id": 1,
      "title": "Reliance Industries Q3 earnings beat estimates",
      "content": "...",
      "url": "https://...",
      "published_at": "2024-01-15T10:30:00",
      "relevance_score": 0.92,
      "sentiment": "positive",
      "impact_level": "high",
      "symbols": ["RELIANCE"]
    }
  ]
}
```

### Get Trending News
```bash
GET /news/trending?limit=20
```

### Get High-Impact Alerts
```bash
GET /news/alerts?impact_level=high&limit=20
```

### Get News Sources
```bash
GET /sources
```

### Health Check
```bash
GET /health
```

### Prometheus Metrics
```bash
GET /metrics
```

### WebSocket Real-Time Updates
```bash
ws://localhost:8000/ws/news/{symbol}
```

## Configuration

Edit `config.py` to customize:

- **Market Hours**: `MARKET_OPEN`, `MARKET_CLOSE`
- **Collection Intervals**: `RSS_INTERVAL`, `SCRAPER_INTERVAL`
- **Deduplication**: `DEDUP_SIMILARITY_THRESHOLD`, `DEDUP_TIME_WINDOW_HOURS`
- **Retention**: `ARTICLE_RETENTION_HOURS`
- **Tracked Symbols**: `TRACKED_SYMBOLS`
- **RSS Feeds**: `RSS_FEEDS`

## Database Schema

### news_sources
- id, name, type, url, is_active, last_success, error_count, config

### news_articles
- id, source_id, title, content, url, published_at, collected_at
- content_hash, symbols, relevance_score, impact_level, sentiment, processed, archived

### duplicate_records
- id, original_article_id, duplicate_article_id, similarity_score, detected_at

### source_health
- id, source_id, status, last_check, error_message, response_time_ms, articles_collected

## Monitoring

### Prometheus Metrics

- `articles_collected_total`: Total articles collected per source
- `articles_processed_total`: Total articles processed
- `articles_deduplicated_total`: Total duplicates detected
- `collection_errors_total`: Collection errors per source
- `collection_duration_seconds`: Collection time per source
- `processing_duration_seconds`: Processing time
- `active_sources`: Number of active sources
- `articles_in_queue`: Unprocessed articles

### Logs

Structured JSON logs are written to stdout. Example:
```json
{
  "event": "Duplicate found by hash",
  "url": "https://...",
  "existing_id": 123,
  "timestamp": "2024-01-15T10:30:00Z"
}
```

## Performance Optimization

- **Connection Pooling**: 20 connections, 40 overflow
- **Async Processing**: aiohttp for concurrent requests
- **Caching**: Redis for frequently accessed data
- **Batch Processing**: Process 100 articles per task
- **Index Optimization**: Indexes on symbols, published_at, collected_at

## Fault Tolerance

- **Circuit Breaker**: Automatic failover after 5 consecutive failures
- **Retry Logic**: Exponential backoff (2-10 seconds)
- **Dead Letter Queue**: Failed jobs stored for manual review
- **Health Checks**: 60-second intervals per source
- **Graceful Degradation**: Continue with available sources

## Integration with Your System

The service exposes a clean REST API for integration:

```python
import requests

# Get latest news for a stock
response = requests.get('http://localhost:8000/news/RELIANCE?limit=10')
articles = response.json()['articles']

# Process articles in your trading algorithm
for article in articles:
    if article['sentiment'] == 'positive' and article['impact_level'] == 'high':
        # Your trading logic here
        pass
```

## Troubleshooting

### Database Connection Issues
```bash
# Check PostgreSQL is running
psql -U news_user -d news_aggregator -c "SELECT 1"
```

### Redis Connection Issues
```bash
# Check Redis is running
redis-cli ping
```

### No Articles Being Collected
1. Check RSS feed URLs are accessible
2. Verify database is initialized: `python migrate.py`
3. Check Celery worker logs for errors
4. Verify source health: `GET /sources`

### High Duplicate Rate
- Adjust `DEDUP_SIMILARITY_THRESHOLD` in config.py
- Increase `DEDUP_TIME_WINDOW_HOURS` for longer dedup window

## Production Deployment

1. **Use environment variables** for all secrets
2. **Enable SSL/TLS** for API endpoints
3. **Configure rate limiting** in FastAPI
4. **Set up log aggregation** (ELK, Datadog, etc.)
5. **Monitor Prometheus metrics** with Grafana
6. **Use managed PostgreSQL** and Redis services
7. **Deploy with Kubernetes** for high availability
8. **Set up automated backups** for database

## Success Metrics

- Availability: 99.9% uptime
- Collection Rate: >1000 articles/day
- Latency: <5 minutes from publication
- Accuracy: >95% relevant articles
- Deduplication: <2% duplicates
- Error Rate: <1% failed collections

## License

MIT
