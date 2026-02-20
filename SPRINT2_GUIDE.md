# Sprint 2 Execution Guide - Market News Classification

## Overview
Capture market-wide news that affects overall momentum. This sprint adds classification to distinguish between stock-specific news, market-wide news (RBI, SEBI, macro), and sector news.

## Success Criteria
- [ ] Market news API endpoint working
- [ ] Articles classified correctly (stock/market/sector)
- [ ] Market impact detection (bullish/bearish/neutral)
- [ ] Event type identification (RBI/SEBI/MACRO/MARKET)
- [ ] All tests passing

## Step-by-Step Execution

### Step 1: Create Services Directory (if not exists)
```bash
mkdir -p services
touch services/__init__.py
```

### Step 2: Add Market Classifier Service
File: `services/market_classifier.py`
- Classifies articles as stock, market, or sector
- Detects market impact (bullish/bearish/neutral)
- Identifies event types (RBI, SEBI, MACRO, MARKET)

### Step 3: Update Database Schema
File: `models.py`
- Added `category` column (stock/market/sector)
- Added `market_impact` column (bullish/bearish/neutral)
- Added `event_type` column (EARNINGS/REGULATORY/etc)

Run migration:
```bash
python migrate.py
```

### Step 4: Update Processing Pipeline
File: `tasks.py`
- Import MarketNewsClassifier
- Add classification step in process_articles task
- Populate category, market_impact, event_type fields

### Step 5: Add Market News API Endpoint
File: `main.py`
- New endpoint: `GET /news/market`
- Query parameters: `impact` (all/bullish/bearish), `limit`
- Returns market-wide news with event types

### Step 6: Restart Services
```bash
# Stop existing services
docker-compose down

# Start fresh
docker-compose up -d

# Wait for services to be ready
sleep 10

# Check health
curl http://localhost:8000/health
```

### Step 7: Run Verification Tests
```bash
python verify_sprint2.py
```

Expected output:
```
============================================================
SPRINT 2 VERIFICATION - Market News Classification
============================================================

[TEST 1] Market News Endpoint
✓ Market News Endpoint working

[TEST 2] Market Impact Filtering
✓ Market impact filtering working

[TEST 3] Classification Fields
✓ Classification fields present

[TEST 4] Database Schema
✓ Database schema updated correctly

[TEST 5] Classifier Logic
✓ Classifier logic working correctly

============================================================
RESULTS: 5/5 tests passed
============================================================
✓ Sprint 2 verification PASSED
```

## Manual Testing

### Test Market News Endpoint
```bash
# Get all market news
curl http://localhost:8000/news/market?limit=5

# Get bullish market news
curl http://localhost:8000/news/market?impact=bullish&limit=5

# Get bearish market news
curl http://localhost:8000/news/market?impact=bearish&limit=5
```

### Test Classification
```bash
# Check if articles have classification fields
curl http://localhost:8000/news/market?limit=1 | jq '.articles[0]'

# Should see:
# {
#   "event_type": "RBI",
#   "market_impact": "bullish",
#   "sentiment": "positive"
# }
```

### Test Classifier Directly
```python
from services.market_classifier import MarketNewsClassifier

classifier = MarketNewsClassifier()

# Test RBI news
result = classifier.classify(
    "RBI announces new policy",
    "Reserve bank announces monetary policy changes",
    []
)
print(result)
# Output: {'category': 'market', 'event_type': 'RBI', 'market_impact': 'neutral'}

# Test stock news
result = classifier.classify(
    "TCS earnings",
    "TCS reported strong Q3 earnings",
    ["TCS"]
)
print(result)
# Output: {'category': 'stock', 'market_impact': 'neutral', 'event_type': None}
```

## Troubleshooting

### Database Migration Failed
```bash
# Check database connection
psql -U news_user -d news_aggregator -c "SELECT 1"

# Re-run migration
python migrate.py

# Check if columns exist
psql -U news_user -d news_aggregator -c "\d news_articles"
```

### No Market News Appearing
1. Check if articles are being collected:
   ```bash
   curl http://localhost:8000/news/RELIANCE?limit=1
   ```

2. Check if articles are being processed:
   ```bash
   # Check Celery worker logs
   docker logs news_aggregator_worker_1
   ```

3. Check classifier is working:
   ```python
   from services.market_classifier import MarketNewsClassifier
   classifier = MarketNewsClassifier()
   result = classifier.classify("RBI announces", "Reserve bank policy", [])
   print(result)
   ```

### API Endpoint Returns 500 Error
```bash
# Check API logs
docker logs news_aggregator_api_1

# Verify database connection
curl http://localhost:8000/health
```

## Rollback Plan

If Sprint 2 fails:

```bash
# Revert code changes
git revert <sprint2-commit>

# Restore database schema
python migrate.py

# Restart services
docker-compose restart

# Verify health
curl http://localhost:8000/health
```

## Performance Metrics

After Sprint 2, you should see:
- Market news classification: <100ms per article
- API response time: <200ms
- Database queries: <50ms
- No performance degradation from Sprint 1

## Next Steps

After Sprint 2 is verified:
1. Commit changes: `git commit -m "Sprint 2: Market news classification"`
2. Create branch: `git checkout -b sprint-3`
3. Start Sprint 3: Sector-level news classification

## Files Modified

- `models.py` - Added classification columns
- `services/market_classifier.py` - New classifier service
- `tasks.py` - Updated processing pipeline
- `main.py` - Added market news endpoint
- `verify_sprint2.py` - Verification tests

## Time Estimate

- Database schema update: 15 minutes
- Classifier implementation: 30 minutes
- Pipeline integration: 20 minutes
- API endpoint: 15 minutes
- Testing & verification: 20 minutes
- **Total: ~2 hours**
