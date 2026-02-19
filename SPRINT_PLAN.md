# News Aggregator - 4 Week Sprint Plan

## Sprint Philosophy
- **Stability First**: Don't break what works
- **Incremental**: One feature per sprint
- **Testable**: Each feature has clear success criteria
- **Reversible**: Can rollback if issues arise

---

## SPRINT 1: Foundation & Stability (Week 1)

### Goal
Get 500 stocks running stably without breaking current system

### Tasks

#### Task 1.1: Load 500 Stocks (2 hours)
```python
# config.py - Add this
TOP_500_STOCKS = {
    "RELIANCE", "TCS", "INFY", "HDFC", "ICICIBANK",
    "SBIN", "WIPRO", "BAJAJFINSV", "MARUTI", "HDFCBANK",
    # ... add all 500
}

TRACKED_SYMBOLS = TOP_500_STOCKS  # Switch from list to set
```

**Success Criteria:**
- [ ] 500 stocks loaded
- [ ] System starts without errors
- [ ] No performance degradation

#### Task 1.2: Optimize Symbol Extraction (1 hour)
```python
# content_processor.py - Replace extract_symbols function
def extract_symbols(text: str) -> List[str]:
    """Fast symbol extraction using set lookup"""
    from config import TRACKED_SYMBOLS
    words = text.upper().split()
    return [w for w in words if w in TRACKED_SYMBOLS]
```

**Success Criteria:**
- [ ] Symbol extraction < 5ms
- [ ] All 500 stocks detected correctly
- [ ] No false positives

#### Task 1.3: Database Tuning (1 hour)
```python
# config.py - Add these
SQLALCHEMY_POOL_SIZE = 50
SQLALCHEMY_MAX_OVERFLOW = 100
SQLALCHEMY_POOL_RECYCLE = 3600
```

**Success Criteria:**
- [ ] Database connections stable
- [ ] No connection pool exhaustion
- [ ] Query performance maintained

#### Task 1.4: Add Monitoring (1 hour)
```python
# metrics.py - Add these
articles_by_symbol = Gauge(
    'articles_by_symbol',
    'Articles collected per symbol',
    ['symbol']
)

symbol_extraction_time = Histogram(
    'symbol_extraction_seconds',
    'Time to extract symbols'
)
```

**Success Criteria:**
- [ ] Metrics collected
- [ ] No performance impact
- [ ] Prometheus scrapes successfully

### Deliverables
- ✅ 500 stocks loaded
- ✅ Optimized symbol extraction
- ✅ Database tuned
- ✅ Monitoring in place

### Testing
```bash
# Verify 500 stocks
curl http://localhost:8000/news/RELIANCE
curl http://localhost:8000/news/TCS
curl http://localhost:8000/news/INFY

# Check metrics
curl http://localhost:8000/metrics | grep symbol_extraction
```

---

## SPRINT 2: Market-Level News (Week 2)

### Goal
Capture market-wide news that affects overall momentum

### Tasks

#### Task 2.1: Update Database Schema (1 hour)
```python
# models.py - Add to NewsArticle
category = Column(String(50))  # 'stock', 'market', 'sector'
market_impact = Column(String(20))  # 'bullish', 'bearish', 'neutral'
event_type = Column(String(50))  # 'EARNINGS', 'REGULATORY', etc.
```

**Success Criteria:**
- [ ] Migration runs without errors
- [ ] Old data still accessible
- [ ] New columns nullable

#### Task 2.2: Create Market Classifier (2 hours)
```python
# services/market_classifier.py
class MarketNewsClassifier:
    MARKET_KEYWORDS = {
        'RBI': ['rbi', 'reserve bank', 'repo rate'],
        'SEBI': ['sebi', 'regulation', 'compliance'],
        'MACRO': ['gdp', 'inflation', 'budget'],
        'MARKET': ['sensex', 'nifty', 'crash'],
    }
    
    def classify(self, title: str, content: str, symbols: list) -> dict:
        if symbols:
            return {'category': 'stock', 'market_impact': 'neutral'}
        
        text = (title + " " + content).lower()
        for category, keywords in self.MARKET_KEYWORDS.items():
            if any(kw in text for kw in keywords):
                return {
                    'category': 'market',
                    'event_type': category,
                    'market_impact': self._get_impact(text)
                }
        
        return {'category': 'other', 'market_impact': 'neutral'}
    
    def _get_impact(self, text: str) -> str:
        bullish = sum(1 for w in ['surge', 'rally', 'gain'] if w in text)
        bearish = sum(1 for w in ['crash', 'fall', 'decline'] if w in text)
        return 'bullish' if bullish > bearish else 'bearish' if bearish > bullish else 'neutral'
```

**Success Criteria:**
- [ ] Classifier works on test articles
- [ ] No false positives
- [ ] Handles edge cases

#### Task 2.3: Update Processing Pipeline (1 hour)
```python
# tasks.py - Update process_articles task
from services.market_classifier import MarketNewsClassifier

classifier = MarketNewsClassifier()
classification = classifier.classify(article.title, article.content, article.symbols)
article.category = classification['category']
article.market_impact = classification['market_impact']
article.event_type = classification.get('event_type')
```

**Success Criteria:**
- [ ] Articles classified correctly
- [ ] Processing time < 100ms per article
- [ ] No data loss

#### Task 2.4: Add Market News API (1 hour)
```python
# main.py - Add endpoint
@app.get("/news/market")
async def get_market_news(
    impact: str = Query("all"),
    limit: int = Query(20, le=100),
    db: Session = Depends(get_db)
):
    query = db.query(NewsArticle).filter(
        NewsArticle.category == 'market',
        NewsArticle.archived == False
    )
    
    if impact != 'all':
        query = query.filter(NewsArticle.market_impact == impact)
    
    articles = query.order_by(NewsArticle.published_at.desc()).limit(limit).all()
    
    return {
        "category": "market",
        "count": len(articles),
        "articles": [...]
    }
```

**Success Criteria:**
- [ ] Endpoint returns market news
- [ ] Filtering works correctly
- [ ] Response time < 200ms

### Deliverables
- ✅ Market news classification
- ✅ Market news API endpoint
- ✅ Database schema updated
- ✅ Processing pipeline updated

### Testing
```bash
# Test market news
curl http://localhost:8000/news/market
curl http://localhost:8000/news/market?impact=bearish
curl http://localhost:8000/news/market?impact=bullish
```

---

## SPRINT 3: Sector-Level News (Week 3)

### Goal
Capture sector-specific news that affects multiple stocks

### Tasks

#### Task 3.1: Add Sector Mapping (1 hour)
```python
# config.py - Add sectors
SECTORS = {
    'BANKING': ['SBIN', 'HDFC', 'ICICIBANK', 'AXISBANK', 'KOTAKBANK'],
    'IT': ['TCS', 'INFY', 'WIPRO', 'HCL', 'TECH'],
    'AUTO': ['MARUTI', 'BAJAJFINSV', 'TATAMOTORS'],
    'PHARMA': ['SUNPHARMA', 'CIPLA', 'LUPIN'],
}
```

**Success Criteria:**
- [ ] All 500 stocks mapped to sectors
- [ ] No unmapped stocks
- [ ] Sectors well-balanced

#### Task 3.2: Update Classifier for Sectors (1 hour)
```python
# services/market_classifier.py - Add sector detection
def classify(self, title: str, content: str, symbols: list) -> dict:
    text = (title + " " + content).lower()
    
    # Check sector keywords
    for sector, stocks in SECTORS.items():
        sector_keywords = [s.lower() for s in stocks]
        if any(kw in text for kw in sector_keywords):
            return {
                'category': 'sector',
                'sector': sector,
                'market_impact': self._get_impact(text)
            }
    
    # ... rest of logic
```

**Success Criteria:**
- [ ] Sector news detected correctly
- [ ] No misclassification
- [ ] Handles multi-sector news

#### Task 3.3: Add Sector API (1 hour)
```python
# main.py - Add endpoint
@app.get("/news/sector/{sector}")
async def get_sector_news(
    sector: str,
    limit: int = Query(20, le=100),
    db: Session = Depends(get_db)
):
    articles = db.query(NewsArticle).filter(
        NewsArticle.category == 'sector',
        NewsArticle.sector == sector.upper(),
        NewsArticle.archived == False
    ).order_by(NewsArticle.published_at.desc()).limit(limit).all()
    
    return {
        "sector": sector.upper(),
        "count": len(articles),
        "articles": [...]
    }
```

**Success Criteria:**
- [ ] Sector endpoint works
- [ ] Returns correct articles
- [ ] Response time < 200ms

#### Task 3.4: Update Dashboard (1 hour)
```html
<!-- dashboard.html - Add sector tabs -->
<button class="tab" onclick="switchTab('sector-banking')">Banking</button>
<button class="tab" onclick="switchTab('sector-it')">IT</button>
<button class="tab" onclick="switchTab('sector-auto')">Auto</button>
<button class="tab" onclick="switchTab('sector-pharma')">Pharma</button>
```

**Success Criteria:**
- [ ] Dashboard shows sector news
- [ ] Tabs work correctly
- [ ] Real-time updates

### Deliverables
- ✅ Sector mapping complete
- ✅ Sector classification working
- ✅ Sector API endpoints
- ✅ Dashboard updated

### Testing
```bash
# Test sector news
curl http://localhost:8000/news/sector/banking
curl http://localhost:8000/news/sector/it
curl http://localhost:8000/news/sector/auto
```

---

## SPRINT 4: Intelligence & Alerts (Week 4)

### Goal
Add smart alerts and correlation analysis

### Tasks

#### Task 4.1: Impact Scoring (1 hour)
```python
# services/impact_scorer.py
class ImpactScorer:
    def score(self, article: dict) -> float:
        score = 0.0
        
        # Event type weight
        weights = {
            'REGULATORY': 0.9,
            'MACRO': 0.8,
            'MERGER': 0.6,
            'EARNINGS': 0.4,
        }
        score += weights.get(article['event_type'], 0.2)
        
        # Sentiment impact
        if article['sentiment'] == 'negative':
            score += 0.15
        elif article['sentiment'] == 'positive':
            score += 0.1
        
        return min(score, 1.0)
```

**Success Criteria:**
- [ ] Scoring algorithm works
- [ ] Scores between 0-1
- [ ] Correlates with importance

#### Task 4.2: Critical Alert Detection (1 hour)
```python
# services/alert_system.py
class AlertSystem:
    CRITICAL_KEYWORDS = {
        'CRASH': ['market crash', 'circuit breaker'],
        'EMERGENCY': ['emergency', 'crisis'],
        'POLICY': ['rbi announces', 'sebi announces'],
    }
    
    def should_alert(self, article: dict) -> bool:
        text = (article['title'] + " " + article['content']).lower()
        
        # Check critical keywords
        for keywords in self.CRITICAL_KEYWORDS.values():
            if any(kw in text for kw in keywords):
                return True
        
        # High impact + negative
        if article['impact_level'] == 'high' and article['sentiment'] == 'negative':
            return True
        
        return False
```

**Success Criteria:**
- [ ] Detects critical news
- [ ] No false positives
- [ ] Fast detection

#### Task 4.3: Add Alert API (1 hour)
```python
# main.py - Add endpoint
@app.get("/news/alerts/critical")
async def get_critical_alerts(
    limit: int = Query(20, le=100),
    db: Session = Depends(get_db)
):
    articles = db.query(NewsArticle).filter(
        NewsArticle.is_critical == True,
        NewsArticle.archived == False
    ).order_by(NewsArticle.published_at.desc()).limit(limit).all()
    
    return {
        "type": "critical_alerts",
        "count": len(articles),
        "articles": [...]
    }
```

**Success Criteria:**
- [ ] Alert endpoint works
- [ ] Returns critical news only
- [ ] Real-time updates

#### Task 4.4: Add Alert Dashboard (1 hour)
```html
<!-- dashboard.html - Add alert section -->
<div class="alert-banner" id="critical-alerts"></div>

<script>
async function checkCriticalAlerts() {
    const response = await fetch(`${API_URL}/news/alerts/critical?limit=5`);
    const data = await response.json();
    
    if (data.count > 0) {
        const banner = document.getElementById('critical-alerts');
        banner.innerHTML = `
            <div class="alert-critical">
                🚨 ${data.count} Critical Alerts
            </div>
        `;
    }
}

// Check every 10 seconds
setInterval(checkCriticalAlerts, 10000);
</script>
```

**Success Criteria:**
- [ ] Alerts display on dashboard
- [ ] Real-time updates
- [ ] Clear visual indication

### Deliverables
- ✅ Impact scoring system
- ✅ Critical alert detection
- ✅ Alert API endpoints
- ✅ Alert dashboard

### Testing
```bash
# Test critical alerts
curl http://localhost:8000/news/alerts/critical

# Test impact scoring
curl http://localhost:8000/news/market | grep impact_score
```

---

## Post-Sprint: Maintenance & Monitoring

### Weekly Tasks
- [ ] Check error rates (should be < 1%)
- [ ] Monitor database size
- [ ] Review slow queries
- [ ] Check memory usage

### Monthly Tasks
- [ ] Optimize database indexes
- [ ] Review and update stock list
- [ ] Analyze collection patterns
- [ ] Plan next improvements

---

## Success Metrics

### Sprint 1
- ✅ 500 stocks loaded
- ✅ No performance degradation
- ✅ Error rate < 1%

### Sprint 2
- ✅ Market news captured
- ✅ Classification accuracy > 90%
- ✅ API response time < 200ms

### Sprint 3
- ✅ Sector news working
- ✅ All sectors covered
- ✅ Dashboard updated

### Sprint 4
- ✅ Critical alerts detected
- ✅ Alert accuracy > 95%
- ✅ Real-time updates working

---

## Rollback Plan

If any sprint fails:

1. **Revert code**: `git revert <commit>`
2. **Restore database**: `python migrate.py`
3. **Restart services**: `docker-compose restart`
4. **Verify health**: `curl http://localhost:8000/health`

---

## Time Estimate

| Sprint | Tasks | Hours | Days |
|--------|-------|-------|------|
| 1 | Foundation | 5 | 1 |
| 2 | Market News | 5 | 1 |
| 3 | Sectors | 4 | 1 |
| 4 | Alerts | 4 | 1 |
| **Total** | | **18** | **4** |

---

## Notes

- Each sprint is independent and can be done separately
- Can pause between sprints for stability
- Each sprint has clear success criteria
- Easy to rollback if issues arise
- Minimal risk to existing system

**Start with Sprint 1 this week!** 🚀
