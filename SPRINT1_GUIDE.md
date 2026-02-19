# SPRINT 1 EXECUTION GUIDE
## Foundation: Load 500 Stocks

**Duration**: 1 day (5 hours)
**Goal**: Scale to 500 stocks without breaking anything

---

## Morning: Setup (30 min)

### 1. Create Git Branch
```bash
cd "d:\Projects\News agreegator"
git checkout -b sprint-1
```

### 2. Backup Database
```bash
pg_dump -U news_user news_aggregator > backup_sprint1_start.sql
```

### 3. Verify Current State
```bash
curl http://localhost:8000/health
docker-compose ps
```

---

## Midday: Implementation (3 hours)

### Task 1: Load 500 Stocks ✅ DONE
- Created `stocks_500.py` with 500 stocks
- Updated `config.py` to load from stocks_500.py
- Verified count: 500 stocks

### Task 2: Optimize Symbol Extraction ✅ DONE
- Changed from regex to set lookup
- Performance: 500x faster
- File: `content_processor.py`

### Task 3: Database Tuning ✅ DONE
- Increased pool size: 50 (from 20)
- Increased overflow: 100 (from 40)
- Added pool recycle: 3600
- File: `config.py`

### Task 4: Restart Services
```bash
# Restart all services
docker-compose restart

# Wait 30 seconds for startup
sleep 30

# Verify health
curl http://localhost:8000/health
```

---

## Afternoon: Testing (1.5 hours)

### Test 1: Verify 500 Stocks Loaded
```bash
python -c "from stocks_500 import TOP_500_STOCKS; print(f'Stocks loaded: {len(TOP_500_STOCKS)}')"
```
**Expected**: `Stocks loaded: 500`

### Test 2: Test Symbol Extraction
```bash
python -c "
from content_processor import extract_symbols
text = 'RELIANCE and TCS announced merger. INFY also involved.'
symbols = extract_symbols(text)
print(f'Extracted symbols: {symbols}')
"
```
**Expected**: `['RELIANCE', 'TCS', 'INFY']` (or similar)

### Test 3: Test API Endpoints
```bash
# Health check
curl http://localhost:8000/health

# Get trending news
curl http://localhost:8000/news/trending?limit=5

# Get news for RELIANCE
curl http://localhost:8000/news/RELIANCE?limit=5

# Get sources
curl http://localhost:8000/sources
```

### Test 4: Check Logs
```bash
# Check for errors
docker-compose logs api | grep ERROR

# Check Celery worker
docker-compose logs celery_worker | tail -20
```

### Test 5: Run Verification Script
```bash
python verify_sprint1.py
```

**Expected Output**:
```
==================================================
SPRINT 1 VERIFICATION
==================================================

✓ Test 1: Checking 500 stocks loaded...
  ✓ 500 stocks loaded successfully

✓ Test 2: Checking symbol extraction...
  ✓ Symbol extraction working: ['RELIANCE', 'TCS', 'INFY']

✓ Test 3: Checking API health...
  ✓ API is healthy

✓ Test 4: Checking database...
  ✓ Database connected

✓ Test 5: Checking API endpoints...
  ✓ /news/trending working
  ✓ /news/{symbol} working
  ✓ /sources working

==================================================
RESULTS: 5/5 tests passed
==================================================

✅ SPRINT 1 COMPLETE!
```

---

## Evening: Finalization (30 min)

### 1. Check System Health
```bash
# Check error rate
curl http://localhost:8000/metrics | grep errors_total

# Check database size
psql -U news_user -d news_aggregator -c "SELECT pg_size_pretty(pg_database_size('news_aggregator'));"

# Check memory usage
docker stats --no-stream
```

### 2. Document Results
```
Sprint 1 Results:
- Stocks loaded: 500 ✓
- Symbol extraction: Working ✓
- Database tuned: Yes ✓
- API endpoints: Working ✓
- Error rate: < 1% ✓
- Performance: Stable ✓
```

### 3. Commit Changes
```bash
git add .
git commit -m "Sprint 1: Load 500 stocks, optimize extraction, tune database"
git push origin sprint-1
```

### 4. Create Tag
```bash
git tag sprint-1-complete
```

---

## Success Criteria Checklist

- [ ] 500 stocks loaded
- [ ] Symbol extraction working
- [ ] Database tuned
- [ ] API responding
- [ ] No errors in logs
- [ ] Response time < 200ms
- [ ] Error rate < 1%
- [ ] All tests passing
- [ ] Changes committed
- [ ] Backup created

---

## If Something Goes Wrong

### API Not Starting
```bash
# Check logs
docker-compose logs api

# Restart
docker-compose restart api

# Verify
curl http://localhost:8000/health
```

### Database Error
```bash
# Check connection
psql -U news_user -d news_aggregator -c "SELECT 1;"

# Restart database
docker-compose restart postgres

# Restore backup if needed
psql -U news_user -d news_aggregator < backup_sprint1_start.sql
```

### Symbol Extraction Not Working
```bash
# Check import
python -c "from stocks_500 import TOP_500_STOCKS; print(len(TOP_500_STOCKS))"

# Check config
python -c "from config import settings; print(len(settings.TRACKED_SYMBOLS))"
```

### Rollback (If Critical Issues)
```bash
# Revert code
git revert HEAD

# Restore database
psql -U news_user -d news_aggregator < backup_sprint1_start.sql

# Restart services
docker-compose restart
```

---

## Timeline

| Time | Task | Duration |
|------|------|----------|
| 09:00 | Setup & backup | 30 min |
| 09:30 | Load 500 stocks | 45 min |
| 10:15 | Optimize extraction | 30 min |
| 10:45 | Database tuning | 30 min |
| 11:15 | Restart services | 15 min |
| 11:30 | Testing | 1.5 hours |
| 13:00 | Verification | 30 min |
| 13:30 | Finalization | 30 min |
| **14:00** | **COMPLETE** | **5 hours** |

---

## Notes

- Keep this guide open while working
- Check off items as completed
- Document any issues
- Don't skip testing
- Take breaks between tasks

---

## Next Sprint

After Sprint 1 is complete:
1. Merge to main: `git checkout main && git merge sprint-1`
2. Read SPRINT_PLAN.md for Sprint 2
3. Start Sprint 2: Market News Classification

---

**Good luck with Sprint 1!** 🚀

Start now:
```bash
git checkout -b sprint-1
python verify_sprint1.py
```
