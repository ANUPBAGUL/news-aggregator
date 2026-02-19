import feedparser
import aiohttp
from datetime import datetime
from typing import List, Dict, Any
from tenacity import retry, stop_after_attempt, wait_exponential
from logger import logger
from content_processor import generate_content_hash, extract_symbols, sanitize_content, validate_article

class RSSCollector:
    def __init__(self):
        self.timeout = aiohttp.ClientTimeout(total=30)
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def fetch_feed(self, url: str) -> Dict[str, Any]:
        """Fetch and parse RSS feed"""
        try:
            async with aiohttp.ClientSession(timeout=self.timeout) as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        content = await response.text()
                        feed = feedparser.parse(content)
                        return {"status": "success", "feed": feed}
                    else:
                        logger.warning(f"RSS fetch failed", url=url, status=response.status)
                        return {"status": "failed", "error": f"HTTP {response.status}"}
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
            
            # Try common formats
            for fmt in ["%a, %d %b %Y %H:%M:%S %z", "%Y-%m-%dT%H:%M:%S%z"]:
                try:
                    return datetime.strptime(date_str, fmt)
                except ValueError:
                    continue
            
            return datetime.utcnow()
        except Exception:
            return datetime.utcnow()
