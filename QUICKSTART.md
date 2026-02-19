# Quick Start Guide

## 1. One-Command Setup (Docker)

```bash
docker-compose up -d
```

Wait 30 seconds for services to initialize, then:

```bash
# Initialize database
docker-compose exec api python migrate.py

# Check health
curl http://localhost:8000/health
```

## 2. Manual Setup (Local)

```bash
# Activate virtual environment
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Setup environment
cp .env.example .env

# Initialize database
python migrate.py

# Start API (Terminal 1)
python main.py

# Start Celery Worker (Terminal 2)
celery -A tasks worker --loglevel=info

# Start Celery Beat (Terminal 3)
celery -A tasks beat --loglevel=info
```

## 3. Verify Installation

```bash
# Health check
curl http://localhost:8000/health

# Get sources
curl http://localhost:8000/sources

# Get trending news
curl http://localhost:8000/news/trending

# Get news for specific stock
curl http://localhost:8000/news/RELIANCE?limit=5
```

## 4. Integration Example

```python
import requests
import json

BASE_URL = "http://localhost:8000"

# Get latest news for RELIANCE
response = requests.get(f"{BASE_URL}/news/RELIANCE?limit=10")
articles = response.json()

print(f"Found {articles['count']} articles for {articles['symbol']}")

for article in articles['articles']:
    print(f"\n{article['title']}")
    print(f"Sentiment: {article['sentiment']}")
    print(f"Impact: {article['impact_level']}")
    print(f"Relevance: {article['relevance_score']:.2f}")
    print(f"URL: {article['url']}")

# Get high-impact alerts
alerts = requests.get(f"{BASE_URL}/news/alerts?impact_level=high").json()
print(f"\n\nHigh-impact alerts: {alerts['count']}")

# Get trending news
trending = requests.get(f"{BASE_URL}/news/trending?limit=5").json()
print(f"\n\nTrending articles: {trending['count']}")
```

## 5. WebSocket Real-Time Updates

```python
import asyncio
import websockets
import json

async def listen_to_news(symbol):
    uri = f"ws://localhost:8000/ws/news/{symbol}"
    async with websockets.connect(uri) as websocket:
        while True:
            data = await websocket.recv()
            articles = json.loads(data)
            print(f"New articles for {articles['symbol']}: {len(articles['articles'])}")
            for article in articles['articles']:
                print(f"  - {article['title']}")

# Listen to RELIANCE news
asyncio.run(listen_to_news("RELIANCE"))
```

## 6. Monitor Metrics

Open browser: http://localhost:9090

Query examples:
- `articles_collected_total` - Total articles collected
- `articles_processed_total` - Total articles processed
- `collection_errors_total` - Collection errors
- `collection_duration_seconds` - Collection latency

## 7. Database Access

```bash
# Connect to PostgreSQL
psql -U news_user -d news_aggregator -h localhost

# Useful queries
SELECT COUNT(*) FROM news_articles;
SELECT * FROM news_sources;
SELECT * FROM news_articles WHERE symbols @> ARRAY['RELIANCE'] LIMIT 5;
```

## 8. Troubleshooting

### No articles appearing?
```bash
# Check Celery worker is running
celery -A tasks inspect active

# Check database has sources
curl http://localhost:8000/sources

# Check logs
docker-compose logs celery_worker
```

### High memory usage?
- Reduce `ARTICLE_RETENTION_HOURS` in config.py
- Increase `CLEANUP_INTERVAL`
- Reduce number of Celery workers

### Slow queries?
- Check database indexes: `\d+ news_articles` in psql
- Monitor with: `SELECT * FROM pg_stat_statements;`

## 9. Production Checklist

- [ ] Set strong database password in .env
- [ ] Enable SSL/TLS for API
- [ ] Configure rate limiting
- [ ] Set up log aggregation
- [ ] Monitor with Prometheus/Grafana
- [ ] Enable database backups
- [ ] Use managed PostgreSQL/Redis
- [ ] Deploy with Kubernetes
- [ ] Set up alerting for errors
- [ ] Document API for team

## 10. Next Steps

1. Customize `TRACKED_SYMBOLS` in config.py for your stocks
2. Add more RSS feeds to `RSS_FEEDS`
3. Implement web scraping for additional sources
4. Integrate with your trading algorithm
5. Set up Grafana dashboards for monitoring
