# News Aggregator System - Quick Start Guide

## Prerequisites

- Python 3.11+
- PostgreSQL 15+
- Redis 7+
- Windows/Linux/macOS

## Step 1: Environment Setup

### 1.1 Create Virtual Environment
```bash
cd "d:\Projects\News agreegator"
python -m venv venv
venv\Scripts\activate  # On Windows
# source venv/bin/activate  # On Linux/macOS
```

### 1.2 Install Dependencies
```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

### 1.3 Configure Environment
```bash
cp .env.example .env
# Edit .env with your database and Redis credentials
```

**Required .env variables:**
```
DATABASE_URL=postgresql://postgres:admin@127.0.0.1:5432/news_aggregator
REDIS_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/1
CELERY_RESULT_BACKEND=redis://localhost:6379/2
```

## Step 2: Initialize System

Run the initialization script to set up database and sources:

```bash
python init_system.py
```

This will:
- ✓ Verify environment configuration
- ✓ Check all dependencies
- ✓ Initialize database schema
- ✓ Create default news sources
- ✓ Verify Redis connectivity

## Step 3: Start Services

### Option A: Automated (Recommended)
```bash
python start_system.py
```

This starts all three services in one command:
- FastAPI server (port 8000)
- Celery worker
- Celery Beat scheduler

### Option B: Manual (3 Terminals)

**Terminal 1 - API Server:**
```bash
python main.py
```

**Terminal 2 - Celery Worker:**
```bash
celery -A tasks worker --loglevel=info
```

**Terminal 3 - Celery Beat Scheduler:**
```bash
celery -A tasks beat --loglevel=info
```

## Step 4: Verify System

### Check System Health
```bash
python diagnose.py
```

### Test API
```bash
# Get health status
curl http://localhost:8000/health

# Get tracked stocks
curl http://localhost:8000/stocks/tracked

# Get news for a stock
curl http://localhost:8000/news/RELIANCE?limit=10

# Get trending news
curl http://localhost:8000/news/trending?limit=10

# View API documentation
# Open browser: http://localhost:8000/docs
```

## Common Issues & Solutions

### Issue: "Database connection failed"
**Solution:**
1. Verify PostgreSQL is running
2. Check DATABASE_URL in .env
3. Ensure database exists: `createdb news_aggregator`

### Issue: "Redis connection failed"
**Solution:**
1. Verify Redis is running: `redis-cli ping`
2. Check REDIS_URL in .env
3. Default: `redis://localhost:6379/0`

### Issue: "No articles being collected"
**Solution:**
1. Check Celery worker is running
2. Check Celery Beat is running
3. Verify RSS feeds are accessible
4. Run: `python diagnose.py`

### Issue: "Celery tasks not running"
**Solution:**
1. Restart Celery worker: `celery -A tasks worker --loglevel=info`
2. Restart Celery Beat: `celery -A tasks beat --loglevel=info`
3. Check Redis connection

### Issue: "API won't start"
**Solution:**
1. Check port 8000 is not in use
2. Verify database is initialized
3. Check .env configuration
4. Run: `python init_system.py`

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    FastAPI Gateway (8000)                   │
│  GET /news/{symbol} | GET /trending | WebSocket /ws        │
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

## API Endpoints

### News Retrieval
- `GET /news/{symbol}` - Get news for a stock
- `GET /news/trending` - Get trending news
- `GET /news/alerts` - Get high-impact alerts
- `GET /news/alerts/critical` - Get critical alerts
- `GET /news/market` - Get market news
- `GET /news/sector/{sector}` - Get sector news

### System Information
- `GET /health` - Health check
- `GET /status` - System status with dependencies
- `GET /sources` - List all news sources
- `GET /stocks/tracked` - List tracked stocks
- `GET /sectors` - List sectors
- `GET /sectors/news` - Get news by sector
- `GET /articles/count` - Article statistics

### Real-Time
- `WebSocket /ws/news/{symbol}` - Real-time updates for a stock

### Monitoring
- `GET /metrics` - Prometheus metrics

## Configuration

Edit `config.py` to customize:

```python
# Market hours (IST)
MARKET_OPEN = "09:15"
MARKET_CLOSE = "15:30"

# Collection intervals (seconds)
RSS_INTERVAL = 300          # 5 minutes
SCRAPER_INTERVAL = 600      # 10 minutes
API_INTERVAL = 900          # 15 minutes

# Deduplication
DEDUP_SIMILARITY_THRESHOLD = 0.85
DEDUP_TIME_WINDOW_HOURS = 48

# Article retention
ARTICLE_RETENTION_HOURS = 48

# Tracked symbols
TRACKED_SYMBOLS = TOP_500_STOCKS  # From stocks_500.py
```

## Monitoring

### View Logs
```bash
# API logs (Terminal 1)
# Celery worker logs (Terminal 2)
# Celery Beat logs (Terminal 3)
```

### Check Metrics
```bash
curl http://localhost:8000/metrics
```

### Database Queries
```bash
# Connect to PostgreSQL
psql -U postgres -d news_aggregator

# Check articles
SELECT COUNT(*) FROM news_articles;

# Check sources
SELECT * FROM news_sources;

# Check duplicates
SELECT COUNT(*) FROM duplicate_records;
```

## Production Deployment

1. Use environment variables for all secrets
2. Enable SSL/TLS for API endpoints
3. Configure rate limiting
4. Set up log aggregation (ELK, Datadog)
5. Monitor with Prometheus + Grafana
6. Use managed PostgreSQL and Redis
7. Deploy with Kubernetes for HA
8. Set up automated backups

## Support

For issues:
1. Run `python diagnose.py` to identify problems
2. Check logs in each terminal
3. Review error messages carefully
4. Verify all services are running
5. Check database and Redis connectivity

## Next Steps

1. ✓ Run `python init_system.py`
2. ✓ Run `python start_system.py`
3. ✓ Open http://localhost:8000/docs
4. ✓ Test API endpoints
5. ✓ Monitor article collection
6. ✓ Configure for production

---

**System Ready!** 🚀

Your News Aggregator is now running and collecting market news.
