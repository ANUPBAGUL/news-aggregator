# Sprint 4 Execution Guide - Intelligence & Alerts

## Overview
Add smart alerts and impact scoring to identify critical market events. This sprint adds intelligence to distinguish between routine news and critical alerts that require immediate attention.

## Success Criteria
- [ ] Impact scoring working (0-1 scale)
- [ ] Critical alert detection working
- [ ] Critical alerts API endpoint working
- [ ] All articles have impact_score field
- [ ] All tests passing

## Step-by-Step Execution

### Step 1: Update Database Schema
File: `models.py`
- Added `is_critical` column (Boolean, default=False)
- Added `impact_score` column (Float, default=0.0)

Run migration:
```bash
python migrate.py
```

### Step 2: Create Impact Scorer Service
File: `services/impact_scorer.py`
- Calculates impact score (0-1) based on article attributes
- Weights: event_type (0.2-0.9), sentiment (0.05-0.15), market_impact (0.05-0.1), category (0.05-0.1)
- Returns normalized score between 0 and 1

### Step 3: Create Alert System Service
File: `services/alert_system.py`
- Detects critical keywords: crash, emergency, policy, merger, bankruptcy
- Triggers alerts on: high impact + negative, market bearish + high impact
- Returns boolean indicating if alert should be triggered

### Step 4: Update Processing Pipeline
File: `tasks.py`
- Import ImpactScorer and AlertSystem
- Calculate impact_score for each article
- Detect critical alerts
- Populate is_critical field

### Step 5: Add Alert Endpoints
File: `main.py`
- New endpoint: `GET /news/alerts/critical`
- Updated endpoints to include impact_score field
- Returns critical alerts with full details

### Step 6: Restart Services
```bash
docker-compose down
docker-compose up -d
sleep 10
curl http://localhost:8000/health
```

### Step 7: Run Verification Tests
```bash
python verify_sprint4.py
```

Expected output:
```
============================================================
SPRINT 4 VERIFICATION - Intelligence & Alerts
============================================================

[TEST 1] Critical Alerts Endpoint
✓ Critical alerts endpoint working

[TEST 2] Impact Score Field
✓ Impact score field present (range: 0-1)

[TEST 3] Database Schema
✓ Database schema updated correctly

[TEST 4] Impact Scorer Logic
✓ Impact scorer logic working correctly

[TEST 5] Alert System Logic
✓ Alert system logic working correctly

[TEST 6] Impact Score in All Endpoints
✓ Impact score present in all endpoints

============================================================
RESULTS: 6/6 tests passed
============================================================
✓ Sprint 4 verification PASSED
```

## Manual Testing

### Get Critical Alerts
```bash
curl http://localhost:8000/news/alerts/critical?limit=5
```

Response:
```json
{
  "type": "critical_alerts",
  "count": 2,
  "articles": [
    {
      "id": 123,
      "title": "Market crash alert",
      "url": "https://...",
      "published_at": "2024-01-15T10:30:00",
      "sentiment": "negative",
      "symbols": ["RELIANCE"],
      "impact_score": 0.85,
      "category": "market",
      "event_type": "MARKET"
    }
  ]
}
```

### Check Impact Scores
```bash
# Get articles with impact scores
curl http://localhost:8000/news/RELIANCE?limit=5 | jq '.articles[] | {title, impact_score}'

# Get trending with impact scores
curl http://localhost:8000/news/trending?limit=5 | jq '.articles[] | {title, impact_score}'
```

### Test Scorer Directly
```python
from services.impact_scorer import ImpactScorer

scorer = ImpactScorer()

# High impact article
article = {
    'event_type': 'REGULATORY',
    'sentiment': 'negative',
    'market_impact': 'bearish',
    'category': 'market'
}
score = scorer.score(article)
print(f"Score: {score}")  # Output: ~0.85

# Low impact article
article = {
    'event_type': None,
    'sentiment': 'neutral',
    'market_impact': 'neutral',
    'category': 'stock'
}
score = scorer.score(article)
print(f"Score: {score}")  # Output: ~0.2
```

### Test Alert System Directly
```python
from services.alert_system import AlertSystem

alert_system = AlertSystem()

# Critical keyword
article = {
    'title': 'Market crash',
    'content': 'Circuit breaker triggered'
}
should_alert = alert_system.should_alert(article, 0.5)
print(f"Alert: {should_alert}")  # Output: True

# High impact + negative
article = {
    'title': 'Earnings miss',
    'content': 'Company misses earnings',
    'sentiment': 'negative'
}
should_alert = alert_system.should_alert(article, 0.8)
print(f"Alert: {should_alert}")  # Output: True
```

## Impact Score Calculation

### Event Type Weights
- REGULATORY: 0.9
- MACRO: 0.8
- RBI: 0.85
- SEBI: 0.8
- MERGER: 0.7
- MARKET: 0.75
- EARNINGS: 0.5
- Other: 0.2

### Sentiment Impact
- Negative: +0.15
- Positive: +0.05
- Neutral: +0.0

### Market Impact
- Bearish: +0.1
- Bullish: +0.05
- Neutral: +0.0

### Category Weight
- Market: +0.1
- Sector: +0.05
- Stock: +0.0

### Final Score
- Normalized to 0-1 range
- Higher score = more critical

## Critical Alert Triggers

### Keyword Detection
- CRASH: market crash, circuit breaker, trading halt
- EMERGENCY: emergency, crisis, urgent
- POLICY: rbi announces, sebi announces, policy change
- MERGER: merger, acquisition, takeover
- BANKRUPTCY: bankruptcy, insolvency, default

### Score-Based Triggers
- Impact score >= 0.7 AND sentiment = negative
- Market news AND bearish AND impact score >= 0.6

## Troubleshooting

### No Critical Alerts Appearing
1. Check if articles are being processed:
   ```bash
   curl http://localhost:8000/news/RELIANCE?limit=1
   ```

2. Check impact scores are being calculated:
   ```bash
   curl http://localhost:8000/news/RELIANCE?limit=1 | jq '.articles[0].impact_score'
   ```

3. Test alert system directly:
   ```python
   from services.alert_system import AlertSystem
   alert_system = AlertSystem()
   result = alert_system.should_alert({'title': 'Market crash', 'content': 'Circuit breaker'}, 0.5)
   print(result)  # Should be True
   ```

### Impact Scores All Zero
1. Check if articles are being processed
2. Verify sentiment analysis is working
3. Check event_type classification

### Database Migration Failed
```bash
psql -U news_user -d news_aggregator -c "SELECT 1"
python migrate.py
psql -U news_user -d news_aggregator -c "\d news_articles" | grep -E "is_critical|impact_score"
```

## Rollback Plan

If Sprint 4 fails:
```bash
git revert <sprint4-commit>
python migrate.py
docker-compose restart
curl http://localhost:8000/health
```

## Performance Metrics

After Sprint 4:
- Impact scoring: <5ms per article
- Alert detection: <5ms per article
- API response time: <200ms
- Database queries: <50ms
- No performance degradation

## Files Modified

- `models.py` - Added is_critical and impact_score columns
- `services/impact_scorer.py` - New impact scorer
- `services/alert_system.py` - New alert system
- `tasks.py` - Added scoring and alert detection
- `main.py` - Added critical alerts endpoint
- `verify_sprint4.py` - Verification tests

## Time Estimate

- Database schema: 10 minutes
- Impact scorer: 15 minutes
- Alert system: 15 minutes
- Pipeline integration: 15 minutes
- API endpoints: 10 minutes
- Testing: 15 minutes
- **Total: ~1.5 hours**

## Next Steps

After Sprint 4 verification:
1. Commit: `git commit -m "Sprint 4: Intelligence & Alerts"`
2. All 4 sprints complete!
3. System ready for production deployment

## Integration Summary

### Sprint 1: Foundation
- 500 stocks loaded
- Symbol extraction optimized
- Database tuned

### Sprint 2: Market News
- Market classification
- Market impact detection
- Market news API

### Sprint 3: Sector News
- Sector mapping (10 sectors)
- Sector classification
- Sector news API

### Sprint 4: Intelligence
- Impact scoring (0-1)
- Critical alert detection
- Critical alerts API

## Complete API

```
GET /health - Health check
GET /news/{symbol} - Stock news
GET /news/trending - Trending news
GET /news/alerts - High-impact alerts
GET /news/alerts/critical - Critical alerts (NEW)
GET /news/market - Market news
GET /news/sector/{sector} - Sector news
GET /sectors - List sectors
GET /sources - News sources
GET /metrics - Prometheus metrics
WS /ws/news/{symbol} - Real-time updates
```

All endpoints now include `impact_score` field!
