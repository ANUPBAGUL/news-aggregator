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
        try:
            headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
            response = requests.get(url, timeout=self.timeout, headers=headers)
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
