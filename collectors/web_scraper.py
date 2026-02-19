import aiohttp
from bs4 import BeautifulSoup
from datetime import datetime
from typing import List, Dict, Any
from tenacity import retry, stop_after_attempt, wait_exponential
from logger import logger
from content_processor import generate_content_hash, extract_symbols, sanitize_content, validate_article

class WebScraper:
    def __init__(self):
        self.timeout = aiohttp.ClientTimeout(total=30)
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def fetch_page(self, url: str) -> str:
        """Fetch webpage content"""
        try:
            async with aiohttp.ClientSession(timeout=self.timeout, headers=self.headers) as session:
                async with session.get(url) as response:
                    if response.status == 200:
                        return await response.text()
                    else:
                        logger.warning(f"Scrape failed", url=url, status=response.status)
                        return None
        except Exception as e:
            logger.error(f"Scrape error", url=url, error=str(e))
            raise
    
    def parse_moneycontrol(self, html: str, source_id: int) -> List[Dict[str, Any]]:
        """Parse MoneyControl articles"""
        articles = []
        try:
            soup = BeautifulSoup(html, 'html.parser')
            
            # Find article containers
            article_elements = soup.find_all('div', class_='article')
            
            for elem in article_elements:
                try:
                    title_elem = elem.find('h2', class_='article-title')
                    content_elem = elem.find('div', class_='article-content')
                    url_elem = elem.find('a', class_='article-link')
                    
                    if not all([title_elem, content_elem, url_elem]):
                        continue
                    
                    title = title_elem.get_text(strip=True)
                    content = content_elem.get_text(strip=True)
                    url = url_elem.get('href', '').strip()
                    
                    if not validate_article(title, content, url):
                        continue
                    
                    content = sanitize_content(content)
                    
                    article = {
                        "source_id": source_id,
                        "title": title[:500],
                        "content": content,
                        "url": url,
                        "published_at": datetime.utcnow(),
                        "content_hash": generate_content_hash(content),
                        "symbols": extract_symbols(title + " " + content),
                    }
                    
                    articles.append(article)
                except Exception as e:
                    logger.warning(f"Failed to parse article element", error=str(e))
                    continue
        except Exception as e:
            logger.error(f"Parse error", error=str(e))
        
        return articles
