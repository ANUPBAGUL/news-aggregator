# Sprint 3 Execution Guide - Sector-Level News Classification

## Overview
Capture sector-specific news that affects multiple stocks in the same sector. This sprint adds sector classification to distinguish between stock-specific, market-wide, and sector-level news.

## Success Criteria
- [ ] Sector mapping complete (10 sectors, 100+ stocks)
- [ ] Sector news API endpoint working
- [ ] Articles classified correctly by sector
- [ ] All sectors accessible via API
- [ ] All tests passing

## Step-by-Step Execution

### Step 1: Add Sector Mapping to Config
File: `config.py`
- Added SECTORS dictionary with 10 sectors
- Each sector maps to relevant stocks
- Sectors: BANKING, IT, AUTO, PHARMA, FMCG, ENERGY, FINANCE, REALTY, METAL, CEMENT

### Step 2: Update Database Schema
File: `models.py`
- Added `sector` column (String(50))
- Stores sector name for sector-level news

Run migration:
```bash
python migrate.py
```

### Step 3: Create Sector Classifier Service
File: `services/sector_classifier.py`
- Classifies articles as sector news if multiple stocks from same sector
- Builds stock-to-sector mapping
- Returns sector name for sector news

### Step 4: Update Processing Pipeline
File: `tasks.py`
- Import SectorNewsClassifier
- Add sector classification after market classification
- Populate sector field for sector-level news

### Step 5: Add Sector News API Endpoints
File: `main.py`
- New endpoint: `GET /news/sector/{sector}`
- New endpoint: `GET /sectors` (list all sectors)
- Returns sector-specific news with symbols

### Step 6: Restart Services
```bash
docker-compose down
docker-compose up -d
sleep 10
curl http://localhost:8000/health
```

### Step 7: Run Verification Tests
```bash
python verify_sprint3.py
```

Expected output:
```
============================================================
SPRINT 3 VERIFICATION - Sector News Classification
============================================================

[TEST 1] Sectors Endpoint
✓ Sectors endpoint working (10 sectors)

[TEST 2] Sector News Endpoint
✓ Sector news endpoint working

[TEST 3] Sector Field in Articles
✓ Sector field present in articles

[TEST 4] Database Schema
✓ Database schema updated correctly

[TEST 5] Classifier Logic
✓ Classifier logic working correctly

[TEST 6] All Sectors Accessible
✓ All 10 sectors accessible

============================================================
RESULTS: 6/6 tests passed
============================================================
✓ Sprint 3 verification PASSED
```

## Manual Testing

### List All Sectors
```bash
curl http://localhost:8000/sectors
```

Response:
```json
{
  "count": 10,
  "sectors": ["BANKING", "IT", "AUTO", "PHARMA", "FMCG", "ENERGY", "FINANCE", "REALTY", "METAL", "CEMENT"]
}
```

### Get Sector News
```bash
# Banking sector news
curl http://localhost:8000/news/sector/BANKING?limit=5

# IT sector news
curl http://localhost:8000/news/sector/IT?limit=5

# Auto sector news
curl http://localhost:8000/news/sector/AUTO?limit=5
```

### Test Classifier Directly
```python
from services.sector_classifier import SectorNewsClassifier

classifier = SectorNewsClassifier()

# Single stock (stock category)
result = classifier.classify("TCS earnings", "TCS reported earnings", ["TCS"])
print(result)
# Output: {'category': 'stock', 'sector': None}

# Multiple stocks from same sector (sector category)
result = classifier.classify("Banking news", "SBIN and HDFC news", ["SBIN", "HDFC"])
print(result)
# Output: {'category': 'sector', 'sector': 'BANKING'}

# No symbols (other category)
result = classifier.classify("Market news", "General market news", [])
print(result)
# Output: {'category': 'other', 'sector': None}
```

## Sector Mapping

### BANKING (10 stocks)
SBIN, HDFC, ICICIBANK, AXISBANK, KOTAKBANK, INDUSIND, FEDERALBNK, IDFCBANK, AUBANK, BANDHANBNK

### IT (10 stocks)
TCS, INFY, WIPRO, HCL, TECH, LTTS, MPHASIS, MINDTREE, COFORGE, PERSISTENT

### AUTO (10 stocks)
MARUTI, BAJAJFINSV, TATAMOTORS, HEROMOTOCO, EICHERMOT, ASHOKLEY, BOSCHLTD, BHEL, SWARAJENG, FORCEMOTORS

### PHARMA (10 stocks)
SUNPHARMA, CIPLA, LUPIN, DRREDDY, BIOCON, DIVISLAB, GLENMARK, ALKEM, CADILAHC, JYOTHYLAB

### FMCG (10 stocks)
NESTLEIND, BRITANNIA, MARICO, GODREJCP, DABUR, COLPAL, EMAMILTD, JYOTHYLAB, PIDILITIND, HINDUNILVR

### ENERGY (10 stocks)
RELIANCE, NTPC, POWERGRID, COALINDIA, ONGC, ADANIPOWER, ADANIGREEN, ADANIPORTS, ADANITRANS, ADANIENSOL

### FINANCE (10 stocks)
BAJAJFINSV, BAJAJFINSERV, HDFCBANK, ICICIBANK, SBIN, HDFC, LT, ASIANPAINT, MARUTI, TATASTEEL

### REALTY (10 stocks)
DLF, OBEROI, LODHA, PRESTIGE, GODREJ, BRIGADE, INDIABULLS, SUNTECK, MAHINDRA, UNITECH

### METAL (10 stocks)
TATASTEEL, HINDALCO, JSWSTEEL, NMDC, VEDL, JINDALSTEL, NATIONALAL, MOIL, SAIL, RATNAMANI

### CEMENT (10 stocks)
ULTRACEMCO, SHREECEM, AMBUJACEMENT, DALMIACEM, HEIDELBERG, RAMCOCEM, JKCEMENT, BIRLACEM, CEMENTCO, GRASIM

## Classification Logic

```
If article has symbols:
  - Count stocks per sector
  - If multiple stocks from same sector OR 3+ stocks total:
    → category = 'sector', sector = dominant_sector
  - Else:
    → category = 'stock', sector = None
Else:
  → category = 'other', sector = None
```

## Troubleshooting

### No Sector News Appearing
1. Check if articles with multiple stocks are being collected
2. Verify sector mapping in config
3. Check classifier logic:
   ```python
   from services.sector_classifier import SectorNewsClassifier
   classifier = SectorNewsClassifier()
   result = classifier.classify("Banking news", "SBIN and HDFC", ["SBIN", "HDFC"])
   print(result)
   ```

### Sector Endpoint Returns 404
```bash
# Verify sectors endpoint works
curl http://localhost:8000/sectors

# Check specific sector
curl http://localhost:8000/news/sector/BANKING
```

### Database Migration Failed
```bash
# Check database connection
psql -U news_user -d news_aggregator -c "SELECT 1"

# Re-run migration
python migrate.py

# Verify sector column exists
psql -U news_user -d news_aggregator -c "\d news_articles" | grep sector
```

## Rollback Plan

If Sprint 3 fails:
```bash
git revert <sprint3-commit>
python migrate.py
docker-compose restart
curl http://localhost:8000/health
```

## Performance Metrics

After Sprint 3:
- Sector classification: <5ms per article
- API response time: <200ms
- Database queries: <50ms
- No performance degradation

## Files Modified

- `config.py` - Added SECTORS mapping
- `models.py` - Added sector column
- `services/sector_classifier.py` - New classifier
- `tasks.py` - Updated processing pipeline
- `main.py` - Added sector endpoints
- `verify_sprint3.py` - Verification tests

## Time Estimate

- Sector mapping: 15 minutes
- Classifier implementation: 20 minutes
- Pipeline integration: 15 minutes
- API endpoints: 15 minutes
- Testing & verification: 15 minutes
- **Total: ~1.5 hours**

## Next Steps

After Sprint 3 verification:
1. Commit: `git commit -m "Sprint 3: Sector news classification"`
2. Create branch: `git checkout -b sprint-4`
3. Start Sprint 4: Intelligence & Alerts
