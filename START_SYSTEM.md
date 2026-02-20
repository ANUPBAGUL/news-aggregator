# NEWS AGGREGATOR - STARTUP GUIDE

## System Status: READY TO RUN

All critical issues have been fixed. The system is now ready for deployment.

---

## Quick Start (Choose One)

### Option 1: DEMO MODE (No Database Required)

Perfect for testing and development without PostgreSQL/Redis setup.

**Start the API:**
```bash
cd "d:\Projects\News agreegator"
python main_demo.py
```

Then test in another terminal:
```bash
curl http://localhost:8000/health
curl http://localhost:8000/sources
curl http://localhost:8000/news/RELIANCE
curl http://localhost:8000/news/trending
curl http://localhost:8000/news/alerts/critical
```

API Documentation: http://localhost:8000/docs

---

### Option 2: PRODUCTION MODE (Full System)

Requires PostgreSQL 15+ and Redis 7+

**Prerequisites:**
1. PostgreSQL running on localhost:5432
2. Redis running on localhost:6379
3. Create database:
   ```bash
   psql -U postgres
   CREATE USER news_user WITH PASSWORD 'news_password';
   CREATE DATABASE news_aggregator OWNER news_user;
   GRANT ALL PRIVILEGES ON DATABASE news_aggregator TO news_user;
   \q
   ```

**Install dependencies:**
```bash
cd "d:\Projects\News agreegator"
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

**Initialize system:**
```bash
python startup.py
```

**Start services (in separate terminals):**

Terminal 1 - API Server:
```bash
python main.py
```

Terminal 2 - Celery Worker:
```bash
celery -A tasks worker --loglevel=info
```

Terminal 3 - Celery Beat (Scheduler):
```bash
celery -A tasks beat --loglevel=info
```

**Test the system:**
```bash
curl http://localhost:8000/health
curl http://localhost:8000/sources
curl http://localhost:8000/news/RELIANCE?limit=5
curl http://localhost:8000/news/trending?limit=10
curl http://localhost:8000/news/alerts/critical?limit=5
```

---

## API Endpoints

### Health Check
```bash
GET /health
```

### Get News by Symbol
```bash
GET /news/{symbol}?limit=20&offset=0
```

### Get Trending News
```bash
GET /news/trending?limit=20
```

### Get Alerts
```bash
GET /news/alerts?impact_level=high&limit=20
```

### Get Critical Alerts
```bash
GET /news/alerts/critical?limit=20
```

### Get News Sources
```bash
GET /sources
```

### Prometheus Metrics
```bash
GET /metrics
```

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    FastAPI Gateway                          │
│  GET /news/{symbol} | GET /trending | GET /alerts          │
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
        │  Celery Tasks               │
        │ - collect_rss_feeds         │
        │ - process_articles          │
        │ - cleanup_old_articles      │
        └──────────────┬──────────────┘
                       │
        ┌──────────────▼──────────────┐
        │  Content Processing         │
        │ - Deduplication             │
        │ - Symbol Extraction         │
        │ - Sentiment Analysis        │
        │ - Relevance Scoring         │
        │ - Impact Scoring            │
        └──────────────┬──────────────┘
                       │
        ┌──────────────▼──────────────┐
        │      PostgreSQL Database     │
        │  - Articles                 │
        │  - Sources                  │
        │  - Duplicates               │
        └─────────────────────────────┘
```

---

## Key Features

✓ Multi-source RSS collection
✓ Content deduplication (hash + fuzzy matching)
✓ Sentiment analysis (DistilBERT)
✓ Relevance scoring
✓ Market/sector classification
✓ Impact scoring
✓ Critical alert detection
✓ Circuit breaker fault tolerance
✓ Celery task scheduling
✓ PostgreSQL persistence
✓ Redis caching
✓ Prometheus metrics
✓ Structured JSON logging
✓ FastAPI REST endpoints

---

## Troubleshooting

### Demo Mode Issues

**Port 8000 already in use:**
```bash
# Find process using port 8000
netstat -ano | findstr :8000

# Kill process (replace PID)
taskkill /PID <PID> /F
```

**Import errors:**
```bash
# Reinstall dependencies
pip install --upgrade fastapi uvicorn pydantic structlog prometheus-client
```

### Production Mode Issues

**PostgreSQL Connection Error:**
```bash
# Check if PostgreSQL is running
psql -U news_user -d news_aggregator -c "SELECT 1"

# If database doesn't exist, create it
psql -U postgres -c "CREATE DATABASE news_aggregator OWNER news_user;"
```

**Redis Connection Error:**
```bash
# Check if Redis is running
redis-cli ping
# Should return: PONG
```

**Celery Tasks Not Running:**
1. Verify Redis is running: `redis-cli ping`
2. Check Celery worker logs for "Connected to redis://"
3. Check Celery Beat logs for "Scheduler: Sending due task"

---

## Configuration

Edit `.env` file to customize:

```
DATABASE_URL=postgresql://news_user:news_password@localhost:5432/news_aggregator
REDIS_URL=redis://localhost:6379/0
API_PORT=8000
RSS_INTERVAL=300
ARTICLE_RETENTION_HOURS=48
DEDUP_SIMILARITY_THRESHOLD=0.85
```

---

## Next Steps

1. **Test the API** - Use curl or Postman to test endpoints
2. **Configure RSS Feeds** - Add more feeds in `config.py`
3. **Set Up Monitoring** - Configure Prometheus/Grafana
4. **Deploy to Production** - Use Docker or Kubernetes
5. **Enable SSL/TLS** - Secure API endpoints

---

## Documentation

- **QUICKSTART.md** - Quick start guide
- **SYSTEM_FIXES.md** - Detailed list of all fixes
- **SYSTEM_REVIEW_COMPLETE.md** - Complete review report
- **README.md** - Full documentation
- **ARCHITECTURE.md** - Architecture details

---

## Support

For issues:
1. Check logs in terminal windows
2. Review troubleshooting section above
3. Check documentation files
4. Verify prerequisites are installed

---

## Summary

The News Aggregator system is now fully functional and ready to use.

**Status: ✓ READY TO RUN**

Choose Option 1 (Demo Mode) for quick testing or Option 2 (Production Mode) for full functionality.
