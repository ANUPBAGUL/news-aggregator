# MANUAL SETUP GUIDE - PostgreSQL 18 (Port 5433)

## Step 1: Reset PostgreSQL Password

Since password authentication is failing, reset it:

### Option A: Using Windows Services (Easiest)

1. Press `Win + R`
2. Type: `services.msc`
3. Find: **postgresql-x64-18**
4. Right-click > **Properties**
5. Click **Log On** tab
6. Select **Local System account**
7. Click **Apply** > **OK**
8. Right-click service > **Restart**

### Option B: Using Command Line

```bash
net stop postgresql-x64-18
net start postgresql-x64-18
```

---

## Step 2: Create Database and User

Open Command Prompt and run:

```bash
E:\posgres\bin\psql.exe -U postgres -p 5433
```

Then paste these SQL commands:

```sql
CREATE USER news_user WITH PASSWORD 'news_password';
CREATE DATABASE news_aggregator OWNER news_user;
GRANT ALL PRIVILEGES ON DATABASE news_aggregator TO news_user;
\q
```

Verify:
```bash
E:\posgres\bin\psql.exe -U news_user -d news_aggregator -p 5433 -c "SELECT 1"
```

---

## Step 3: Start Redis

```bash
E:\Redis-x64-3.0.504\redis-server.exe
```

Verify in another terminal:
```bash
redis-cli ping
```

---

## Step 4: Install Dependencies

```bash
cd "d:\Projects\News agreegator"
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

---

## Step 5: Initialize Database

```bash
cd "d:\Projects\News agreegator"
python startup.py
```

---

## Step 6: Start Services (4 Terminals)

### Terminal 1 - API Server
```bash
cd "d:\Projects\News agreegator"
python main.py
```

### Terminal 2 - Celery Worker
```bash
cd "d:\Projects\News agreegator"
celery -A tasks worker --loglevel=info
```

### Terminal 3 - Celery Beat
```bash
cd "d:\Projects\News agreegator"
celery -A tasks beat --loglevel=info
```

### Terminal 4 - Monitor (Optional)
```bash
cd "d:\Projects\News agreegator"
celery -A tasks events
```

---

## Step 7: Test

```bash
curl http://localhost:8000/health
curl http://localhost:8000/sources
curl http://localhost:8000/news/RELIANCE?limit=5
```

Or visit: http://localhost:8000/docs

---

## Troubleshooting

### PostgreSQL Won't Connect
```bash
tasklist | findstr postgres
```

If not running:
```bash
net start postgresql-x64-18
```

### Check Port 5433
```bash
netstat -ano | findstr 5433
```

### Check Redis
```bash
redis-cli ping
```

---

## Configuration

The `.env` file is already configured for port 5433:
```
DATABASE_URL=postgresql://news_user:news_password@localhost:5433/news_aggregator
```

---

## Status

Once all 4 terminals are running:
- API: http://localhost:8000
- Docs: http://localhost:8000/docs
- Health: http://localhost:8000/health

**READY FOR PRODUCTION**

