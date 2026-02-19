import os
from pydantic_settings import BaseSettings
from typing import List, Dict, Any

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "postgresql://user:password@localhost:5432/news_aggregator"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # API
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    API_WORKERS: int = 4
    
    # Celery
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"
    
    # Market hours (IST)
    MARKET_OPEN: str = "09:15"
    MARKET_CLOSE: str = "15:30"
    MARKET_TIMEZONE: str = "Asia/Kolkata"
    
    # Collection intervals (seconds)
    RSS_INTERVAL: int = 300  # 5 minutes
    SCRAPER_INTERVAL: int = 600  # 10 minutes
    API_INTERVAL: int = 900  # 15 minutes
    
    # Processing
    DEDUP_SIMILARITY_THRESHOLD: float = 0.85
    DEDUP_TIME_WINDOW_HOURS: int = 24
    MIN_RELEVANCE_SCORE: float = 0.3
    ARTICLE_RETENTION_HOURS: int = 48
    CLEANUP_INTERVAL: int = 3600  # 1 hour
    
    # Monitoring
    METRICS_PORT: int = 9090
    HEALTH_CHECK_INTERVAL: int = 60
    ERROR_RATE_THRESHOLD: float = 0.05
    COLLECTION_DELAY_THRESHOLD: int = 900  # 15 minutes
    
    # Stock symbols to track (500 stocks)
    TRACKED_SYMBOLS: set = None  # Loaded from stocks_500.py
    
    def __init__(self):
        from stocks_500 import TOP_500_STOCKS
        self.TRACKED_SYMBOLS = TOP_500_STOCKS
    
    # RSS Feeds
    RSS_FEEDS: List[Dict[str, Any]] = [
        {
            "name": "Economic Times",
            "url": "https://economictimes.indiatimes.com/markets/rssfeeds/1977021501.cms",
            "priority": 1
        },
        {
            "name": "Business Standard",
            "url": "https://www.business-standard.com/rss/markets-106.rss",
            "priority": 1
        },
        {
            "name": "Mint",
            "url": "https://www.livemint.com/rss/markets",
            "priority": 1
        },
        {
            "name": "MoneyControl",
            "url": "https://www.moneycontrol.com/rss/business.xml",
            "priority": 1
        }
    ]
    
    # Scraper configs
    SCRAPER_CONFIGS: Dict[str, Any] = {
        "moneycontrol": {
            "base_url": "https://www.moneycontrol.com",
            "selectors": {
                "title": "h1.article-title",
                "content": ".article-content",
                "date": ".article-date"
            }
        }
    }
    
    # Database tuning for 500 stocks
    SQLALCHEMY_POOL_SIZE = 50
    SQLALCHEMY_MAX_OVERFLOW = 100
    SQLALCHEMY_POOL_RECYCLE = 3600
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
