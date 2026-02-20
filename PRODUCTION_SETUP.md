# PRODUCTION SYSTEM SETUP GUIDE

## Current Status
- Demo system is running on http://localhost:8000
- Production system requires PostgreSQL and Redis

---

## Prerequisites

### 1. PostgreSQL 15+
**Download**: https://www.postgresql.org/download/windows/

**Installation**:
1. Download PostgreSQL installer
2. Run installer
3. Set password for `postgres` user
4. Keep default port 5433
5. Complete installation

**Verify Installation**:
```bash
E:\posgres\bin\psql.exe --version
```

### 2. Redis 7+
**Download**: https://github.com/microsoftarchive/redis/releases

**Installation Option A - Direct Download**:
1. Download Redis for Windows
2. Extract to a folder
3. Run `redis-server.exe`

**Installation Option B - Chocolatey**:
```bash
choco install redis-64
```

**Verify Installation**:
```bash
redis-cli ping
# Should return: PONG
```

---

## Setup Steps

### Step 1: Create PostgreSQL Database

Open Command Prompt and run:

```bash
E:\posgres\bin\psql.exe -U postgres
```

Then execute these SQL commands:

```sql
CREATE USER news_user WITH PASSWORD 'news_password';
CREATE DATABASE news_aggregator OWNER news_user;
GRANT ALL PRIVILEGES ON DATABASE news_aggregator TO news_user;
\q
```

**Verify**:
```bash
E:\posgres\bin\psql.exe -U news_user -d news_aggregator -c "SELECT 1"
# Should return: 1
```

### Step 2: Start Redis

Open Command Prompt and run:

```bash
redis-server
```

**Verify** (in another terminal):
```bash
redis-cli ping
# Should return: PONG
```

### Step 3: Install Python Dependencies

```bash
cd "d:\Projects\News agreegator"
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

### Step 4: Initialize Database

```bash
cd "d:\Projects\News agreegator"
python startup.py
```

Expected output:
```
[*] Initializing database...
[+] Database schema created
[+] Seeded 4 news sources
```

---

## Start Production System

Open 4 separate Command Prompt windows:

### Terminal 1: API Server

```bash
cd "d:\Projects\News agreegator"
python main.py
```

Expected output:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

### Terminal 2: Celery Worker

```bash
cd "d:\Projects\News agreegator"
celery -A tasks worker --loglevel=info
```

Expected output:
```
Connected to redis://localhost:6379/1
celery@HOSTNAME ready.
```

### Terminal 3: Celery Beat (Scheduler)

```bash
cd "d:\Projects\News agreegator"
celery -A tasks beat --loglevel=info
```

Expected output:
```
Scheduler: Sending due task collect-rss-feeds
Scheduler: Sending due task process-articles
```

### Terminal 4: Monitor (Optional)

```bash
cd "d:\Projects\News agreegator"
celery -A tasks events
```

---

## Test Production System

Once all services are running:

```bash
# Health check
curl http://localhost:8000/health

# Get sources
curl http://localhost:8000/sources

# Get news for RELIANCE
curl http://localhost:8000/news/RELIANCE?limit=5

# Get trending news
curl http://localhost:8000/news/trending?limit=10

# Get critical alerts
curl http://localhost:8000/news/alerts/critical?limit=5
```

Or run the test script:

```bash
python test_api.py
```

---

## API Documentation

Access interactive API docs:
- **URL**: http://localhost:8000/docs
- **Alternative**: http://localhost:8000/redoc

---

## Troubleshooting

### PostgreSQL Connection Error

```bash
# Check if PostgreSQL is running
E:\posgres\bin\psql.exe -U news_user -d news_aggregator -c "SELECT 1"

# If error, check PostgreSQL service
# Windows Services > PostgreSQL > Start
```

### Redis Connection Error

```bash
# Check if Redis is running
redis-cli ping

# If error, start Redis
redis-server
```

### Database Already Exists

```bash
# Drop and recreate
E:\posgres\bin\psql.exe -U postgres
DROP DATABASE news_aggregator;
CREATE DATABASE news_aggregator OWNER news_user;
\q

# Then run startup again
python startup.py
```

### Celery Worker Not Connecting

```bash
# Check Redis is running
redis-cli ping

# Check Celery broker URL in .env
# Should be: redis://localhost:6379/1
```

### Port 8000 Already in Use

```bash
# Find process using port 8000
netstat -ano | findstr :8000

# Kill process (replace PID)
taskkill /PID <PID> /F

# Or change port in config.py
# API_PORT=8001
```

---

## Configuration

Edit `.env` file to customize:

```
# Database
DATABASE_URL=postgresql://news_user:news_password@localhost:5432/news_aggregator

# Redis
REDIS_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/1
CELERY_RESULT_BACKEND=redis://localhost:6379/2

# API
API_HOST=0.0.0.0
API_PORT=8000

# Collection
RSS_INTERVAL=300
ARTICLE_RETENTION_HOURS=48
DEDUP_SIMILARITY_THRESHOLD=0.85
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

## Monitoring

### Check Database

```bash
E:\posgres\bin\psql.exe -U news_user -d news_aggregator

# View articles
SELECT COUNT(*) FROM news_articles;

# View sources
SELECT * FROM news_sources;

# View duplicates
SELECT COUNT(*) FROM duplicate_records;

\q
```

### Check Redis

```bash
redis-cli

# View keys
KEYS *

# View queue
LLEN celery

# Exit
EXIT
```

### Check Logs

- **API Logs**: Terminal 1 (main.py)
- **Worker Logs**: Terminal 2 (celery worker)
- **Scheduler Logs**: Terminal 3 (celery beat)

---

## Performance Tuning

### Database Connection Pool

Edit `database.py`:
```python
pool_size=20,      # Increase for more connections
max_overflow=40,   # Increase for overflow
```

### Celery Workers

Run multiple workers:
```bash
celery -A tasks worker --loglevel=info --concurrency=4
```

### Redis Memory

Check Redis memory usage:
```bash
redis-cli INFO memory
```

---

## Production Deployment

### Docker

```bash
docker-compose up -d
```

### Kubernetes

```bash
kubectl apply -f k8s/
```

### Cloud Deployment

- AWS: Use RDS for PostgreSQL, ElastiCache for Redis
- Azure: Use Azure Database for PostgreSQL, Azure Cache for Redis
- GCP: Use Cloud SQL for PostgreSQL, Cloud Memorystore for Redis

---

## Next Steps

1. ✓ Install PostgreSQL
2. ✓ Install Redis
3. ✓ Create database
4. ✓ Install dependencies
5. ✓ Initialize database
6. ✓ Start all services
7. ✓ Test endpoints
8. Configure additional RSS feeds
9. Set up monitoring
10. Deploy to production

---

## Support

For issues:
1. Check logs in each terminal
2. Verify PostgreSQL is running
3. Verify Redis is running
4. Check .env configuration
5. Review troubleshooting section

---

## Summary

The production system is now ready to deploy with:
- PostgreSQL for data persistence
- Redis for caching and task queue
- Celery for background jobs
- FastAPI for REST API
- Full news aggregation pipeline

**Status: READY FOR PRODUCTION**
