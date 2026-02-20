# ADDITIONAL CRITICAL FIXES

## Fix 7: Symbol Extraction - Database-Driven Approach

**File**: `content_processor.py` - Replace `extract_symbols()` function

```python
def extract_symbols(text: str) -> List[str]:
    """Extract symbols from text using database lookup"""
    if not text:
        return []
    
    symbols = set()
    text_upper = text.upper()
    words = text_upper.split()
    
    # Strategy 1: Direct word matching
    for word in words:
        clean_word = word.strip('.,;:!?()[]{}"\'-')
        if clean_word in settings.TRACKED_SYMBOLS:
            symbols.add(clean_word)
    
    # Strategy 2: Company name mapping (expanded)
    company_keywords = {
        'RELIANCE': ['RELIANCE', 'RIL', 'MUKESH AMBANI'],
        'TCS': ['TCS', 'TATA CONSULTANCY', 'TATA CONSULTANCY SERVICES'],
        'INFY': ['INFOSYS', 'INFY', 'INFOSYS LIMITED'],
        'WIPRO': ['WIPRO', 'WIPRO LIMITED'],
        'HDFC': ['HDFC', 'HDFC LIMITED'],
        'HDFCBANK': ['HDFC BANK', 'HDFCBANK'],
        'ICICIBANK': ['ICICI', 'ICICI BANK', 'ICICIBANK'],
        'AXISBANK': ['AXIS', 'AXIS BANK', 'AXISBANK'],
        'KOTAKBANK': ['KOTAK', 'KOTAK BANK', 'KOTAKBANK'],
        'SBIN': ['SBI', 'STATE BANK', 'STATE BANK OF INDIA'],
        'MARUTI': ['MARUTI', 'MARUTISUZUKI', 'MARUTI SUZUKI'],
        'TATAMOTORS': ['TATA MOTORS', 'TATAMOTORS'],
        'TATASTEEL': ['TATA STEEL', 'TATASTEEL'],
        'SUNPHARMA': ['SUN PHARMA', 'SUNPHARMA', 'SUN PHARMACEUTICAL'],
        'DRREDDY': ['DR REDDY', 'DRREDDY', 'DR REDDY\'S'],
        'CIPLA': ['CIPLA', 'CIPLA LIMITED'],
        'LUPIN': ['LUPIN', 'LUPIN LIMITED'],
        'BAJAJFINSV': ['BAJAJ', 'BAJAJFINSV', 'BAJAJ FINSERV'],
        'BHARTIARTL': ['BHARTI', 'BHARTI AIRTEL', 'AIRTEL'],
        'NTPC': ['NTPC', 'NATIONAL THERMAL POWER'],
        'POWERGRID': ['POWERGRID', 'POWER GRID'],
        'ONGC': ['ONGC', 'OIL AND NATURAL GAS'],
    }
    
    for symbol, keywords in company_keywords.items():
        if symbol in settings.TRACKED_SYMBOLS:
            for keyword in keywords:
                if keyword in text_upper:
                    symbols.add(symbol)
                    break
    
    return list(symbols)
```

---

## Fix 8: Circuit Breaker Integration

**File**: `collectors/rss_collector.py` - Add circuit breaker

```python
import feedparser
import requests
from datetime import datetime
from typing import List, Dict, Any
from tenacity import retry, stop_after_attempt, wait_exponential
from logger import logger
from content_processor import generate_content_hash, extract_symbols, sanitize_content, validate_article
from services.circuit_breaker import CircuitBreaker

class RSSCollector:
    def __init__(self):
        self.timeout = 30
        self.circuit_breaker = CircuitBreaker(failure_threshold=5, recovery_timeout=300)
    
    def fetch_feed(self, url: str) -> Dict[str, Any]:
        """Fetch and parse RSS feed with circuit breaker protection"""
        try:
            return self.circuit_breaker.call(self._fetch_feed_internal, url)
        except Exception as e:
            logger.error(f"Circuit breaker open or fetch failed", url=url, error=str(e))
            return {"status": "failed", "error": str(e)}
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def _fetch_feed_internal(self, url: str) -> Dict[str, Any]:
        """Internal fetch with retry logic"""
        try:
            response = requests.get(url, timeout=self.timeout)
            if response.status_code == 200:
                feed = feedparser.parse(response.content)
                return {"status": "success", "feed": feed}
            else:
                logger.warning(f"RSS fetch failed", url=url, status=response.status_code)
                return {"status": "failed", "error": f"HTTP {response.status_code}"}
        except Exception as e:
            logger.error(f"RSS fetch error", url=url, error=str(e))
            raise
    
    def parse_entries(self, feed: Dict, source_id: int) -> List[Dict[str, Any]]:
        """Parse feed entries into article format"""
        articles = []
        
        for entry in feed.get("entries", []):
            try:
                title = entry.get("title", "").strip()
                content = entry.get("summary", "").strip()
                url = entry.get("link", "").strip()
                
                if not validate_article(title, content, url):
                    continue
                
                content = sanitize_content(content)
                published_at = self._parse_date(entry.get("published", ""))
                
                article = {
                    "source_id": source_id,
                    "title": title[:500],
                    "content": content,
                    "url": url,
                    "published_at": published_at,
                    "content_hash": generate_content_hash(content),
                    "symbols": extract_symbols(title + " " + content),
                }
                
                articles.append(article)
            except Exception as e:
                logger.warning(f"Failed to parse entry", error=str(e))
                continue
        
        return articles
    
    def _parse_date(self, date_str: str) -> datetime:
        """Parse date from various formats"""
        try:
            if not date_str:
                return datetime.utcnow()
            
            for fmt in ["%a, %d %b %Y %H:%M:%S %z", "%Y-%m-%dT%H:%M:%S%z"]:
                try:
                    return datetime.strptime(date_str, fmt)
                except ValueError:
                    continue
            
            return datetime.utcnow()
        except Exception:
            return datetime.utcnow()
```

---

## Fix 9: Cleanup Task - Use Config Value

**File**: `tasks.py` - Update `cleanup_old_articles()` task

```python
@celery_app.task(name="cleanup_old_articles")
def cleanup_old_articles():
    """Delete articles older than configured retention period"""
    try:
        db = get_session()
        cutoff_time = datetime.utcnow() - timedelta(hours=settings.ARTICLE_RETENTION_HOURS)
        
        old_articles = db.query(NewsArticle).filter(
            NewsArticle.collected_at < cutoff_time
        ).all()
        
        deleted_count = 0
        for article in old_articles:
            db.delete(article)
            deleted_count += 1
        
        db.commit()
        logger.info(f"Deleted old articles", count=deleted_count, retention_hours=settings.ARTICLE_RETENTION_HOURS)
        
        # Also cleanup old duplicate records
        from services.deduplication import DeduplicationService
        dedup_service = DeduplicationService(db)
        dedup_service.cleanup_old_duplicates()
        
        db.close()
        return {"status": "success", "deleted_count": deleted_count}
    except Exception as exc:
        logger.error(f"Cleanup failed", error=str(exc))
        raise
```

---

## Fix 10: Sector Classifier Logic

**File**: `services/sector_classifier.py` - Fix classification logic

```python
from config import settings

class SectorNewsClassifier:
    def __init__(self):
        self.sector_stocks = settings.SECTORS
        self.stock_to_sector = {}
        for sector, stocks in self.sector_stocks.items():
            for stock in stocks:
                self.stock_to_sector[stock.upper()] = sector
    
    def classify(self, title: str, content: str, symbols: list) -> dict:
        """Classify article as sector news if multiple stocks from same sector"""
        if not symbols:
            return {'category': 'other', 'sector': None}
        
        text = (title + " " + content).lower()
        sectors_found = {}
        
        for symbol in symbols:
            sector = self.stock_to_sector.get(symbol.upper())
            if sector:
                sectors_found[sector] = sectors_found.get(sector, 0) + 1
        
        if not sectors_found:
            return {'category': 'stock', 'sector': None}
        
        # If 2+ stocks from SAME sector, classify as sector news
        max_sector = max(sectors_found, key=sectors_found.get)
        if sectors_found[max_sector] >= 2:  # FIXED: Require 2+ from same sector
            return {'category': 'sector', 'sector': max_sector}
        
        return {'category': 'stock', 'sector': None}
    
    def get_sector_keywords(self, sector: str) -> list:
        """Get keywords for a sector"""
        keywords = {
            'BANKING': ['bank', 'npa', 'credit', 'deposit', 'loan', 'rbi'],
            'IT': ['software', 'tech', 'it', 'digital', 'cloud', 'ai'],
            'AUTO': ['auto', 'vehicle', 'car', 'production', 'sales', 'export'],
            'PHARMA': ['pharma', 'drug', 'medicine', 'fda', 'clinical', 'vaccine'],
            'FMCG': ['fmcg', 'consumer', 'brand', 'retail', 'sales', 'volume'],
            'ENERGY': ['energy', 'oil', 'gas', 'power', 'renewable', 'coal'],
            'FINANCE': ['finance', 'insurance', 'investment', 'fund', 'portfolio'],
            'REALTY': ['real estate', 'property', 'housing', 'construction', 'land'],
            'METAL': ['metal', 'steel', 'aluminum', 'copper', 'mining', 'ore'],
            'CEMENT': ['cement', 'concrete', 'construction', 'infrastructure'],
        }
        return keywords.get(sector, [])
```

---

## Fix 11: Impact Scorer - Add Missing Event Types

**File**: `services/impact_scorer.py`

```python
class ImpactScorer:
    def score(self, article: dict) -> float:
        """Calculate impact score (0-1) based on article attributes"""
        score = 0.0
        
        # Event type weight - COMPREHENSIVE
        event_weights = {
            'REGULATORY': 0.9,
            'MACRO': 0.8,
            'MERGER': 0.85,
            'ACQUISITION': 0.85,
            'EARNINGS': 0.6,
            'RBI': 0.85,
            'SEBI': 0.8,
            'MARKET': 0.75,
            'IPO': 0.8,
            'DELISTING': 0.9,
            'DIVIDEND': 0.5,
            'SPLIT': 0.5,
            'BANKRUPTCY': 0.95,
            'INSOLVENCY': 0.9,
            'FRAUD': 0.95,
            'SUSPENSION': 0.85,
        }
        score += event_weights.get(article.get('event_type'), 0.2)
        
        # Sentiment impact
        if article.get('sentiment') == 'negative':
            score += 0.15
        elif article.get('sentiment') == 'positive':
            score += 0.05
        
        # Market impact
        if article.get('market_impact') == 'bearish':
            score += 0.1
        elif article.get('market_impact') == 'bullish':
            score += 0.05
        
        # Category weight
        if article.get('category') == 'market':
            score += 0.1
        elif article.get('category') == 'sector':
            score += 0.05
        
        return min(score, 1.0)
```

---

## Fix 12: Market Classifier - Better Impact Detection

**File**: `services/market_classifier.py`

```python
class MarketNewsClassifier:
    MARKET_KEYWORDS = {
        'RBI': ['rbi', 'reserve bank', 'repo rate', 'monetary policy'],
        'SEBI': ['sebi', 'regulation', 'compliance', 'circular'],
        'MACRO': ['gdp', 'inflation', 'budget', 'fiscal'],
        'MARKET': ['sensex', 'nifty', 'crash', 'circuit breaker', 'market close'],
    }
    
    def classify(self, title: str, content: str, symbols: list) -> dict:
        """Classify article as stock, market, or sector news"""
        if symbols:
            return {
                'category': 'stock',
                'market_impact': 'neutral',
                'event_type': None
            }
        
        text = (title + " " + content).lower()
        
        for category, keywords in self.MARKET_KEYWORDS.items():
            if any(kw in text for kw in keywords):
                return {
                    'category': 'market',
                    'event_type': category,
                    'market_impact': self._get_impact(text)
                }
        
        return {
            'category': 'other',
            'market_impact': 'neutral',
            'event_type': None
        }
    
    def _get_impact(self, text: str) -> str:
        """Determine market impact from text - IMPROVED"""
        bullish_words = ['surge', 'rally', 'gain', 'rise', 'boost', 'positive', 'strong', 'growth']
        bearish_words = ['crash', 'fall', 'decline', 'drop', 'negative', 'concern', 'weak', 'loss']
        
        bullish = sum(1 for w in bullish_words if w in text)
        bearish = sum(1 for w in bearish_words if w in text)
        
        # If equal, check for specific patterns
        if bullish == bearish:
            if any(word in text for word in ['but', 'however', 'despite']):
                # Mixed sentiment - lean bearish
                return 'bearish' if bearish > 0 else 'neutral'
            return 'neutral'
        
        if bullish > bearish:
            return 'bullish'
        else:
            return 'bearish'
```

