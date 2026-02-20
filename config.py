import os
from pydantic_settings import BaseSettings
from pydantic import field_validator
from typing import List, Dict, Any

class Settings(BaseSettings):
    DATABASE_URL: str
    REDIS_URL: str
    CELERY_BROKER_URL: str
    CELERY_RESULT_BACKEND: str
    
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    API_WORKERS: int = 4
    
    MARKET_OPEN: str = "09:15"
    MARKET_CLOSE: str = "15:30"
    MARKET_TIMEZONE: str = "Asia/Kolkata"
    
    RSS_INTERVAL: int = 300
    SCRAPER_INTERVAL: int = 600
    API_INTERVAL: int = 900
    
    DEDUP_SIMILARITY_THRESHOLD: float = 0.85
    DEDUP_TIME_WINDOW_HOURS: int = 48
    MIN_RELEVANCE_SCORE: float = 0.3
    ARTICLE_RETENTION_HOURS: int = 48
    CLEANUP_INTERVAL: int = 43200
    
    METRICS_PORT: int = 9090
    HEALTH_CHECK_INTERVAL: int = 60
    ERROR_RATE_THRESHOLD: float = 0.05
    COLLECTION_DELAY_THRESHOLD: int = 900
    
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"
    
    TRACKED_SYMBOLS: set = set()
    
    @field_validator('DATABASE_URL', 'REDIS_URL', 'CELERY_BROKER_URL', 'CELERY_RESULT_BACKEND')
    @classmethod
    def validate_urls(cls, v):
        if not v:
            raise ValueError("Required environment variable not set")
        return v
    
    def model_post_init(self, __context):
        from stocks_500 import TOP_500_STOCKS
        self.TRACKED_SYMBOLS = TOP_500_STOCKS
    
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
    
    SQLALCHEMY_POOL_SIZE: int = 50
    SQLALCHEMY_MAX_OVERFLOW: int = 100
    SQLALCHEMY_POOL_RECYCLE: int = 3600
    
    SECTORS: Dict[str, List[str]] = {
        'BANKING': ['SBIN', 'HDFC', 'ICICIBANK', 'AXISBANK', 'KOTAKBANK', 'INDUSIND', 'FEDERALBNK', 'IDFCBANK', 'AUBANK', 'BANDHANBNK'],
        'IT': ['TCS', 'INFY', 'WIPRO', 'HCL', 'TECH', 'LTTS', 'MPHASIS', 'MINDTREE', 'COFORGE', 'PERSISTENT'],
        'AUTO': ['MARUTI', 'BAJAJFINSV', 'TATAMOTORS', 'HEROMOTOCO', 'EICHERMOT', 'ASHOKLEY', 'BOSCHLTD', 'BHEL', 'SWARAJENG', 'FORCEMOTORS'],
        'PHARMA': ['SUNPHARMA', 'CIPLA', 'LUPIN', 'DRREDDY', 'BIOCON', 'DIVISLAB', 'GLENMARK', 'ALKEM', 'CADILAHC', 'JYOTHYLAB'],
        'FMCG': ['NESTLEIND', 'BRITANNIA', 'MARICO', 'GODREJCP', 'DABUR', 'COLPAL', 'EMAMILTD', 'JYOTHYLAB', 'PIDILITIND', 'HINDUNILVR'],
        'ENERGY': ['RELIANCE', 'NTPC', 'POWERGRID', 'COALINDIA', 'ONGC', 'ADANIPOWER', 'ADANIGREEN', 'ADANIPORTS', 'ADANITRANS', 'ADANIENSOL'],
        'FINANCE': ['BAJAJFINSV', 'BAJAJFINSERV', 'HDFCBANK', 'ICICIBANK', 'SBIN', 'HDFC', 'LT', 'ASIANPAINT', 'MARUTI', 'TATASTEEL'],
        'REALTY': ['DLF', 'OBEROI', 'LODHA', 'PRESTIGE', 'GODREJ', 'BRIGADE', 'INDIABULLS', 'SUNTECK', 'MAHINDRA', 'UNITECH'],
        'METAL': ['TATASTEEL', 'HINDALCO', 'JSWSTEEL', 'NMDC', 'VEDL', 'JINDALSTEL', 'NATIONALAL', 'MOIL', 'SAIL', 'RATNAMANI'],
        'CEMENT': ['ULTRACEMCO', 'SHREECEM', 'AMBUJACEMENT', 'DALMIACEM', 'HEIDELBERG', 'RAMCOCEM', 'JKCEMENT', 'BIRLACEM', 'CEMENTCO', 'GRASIM'],
    }
    
    class Config:
        env_file = ".env"
        case_sensitive = True

try:
    settings = Settings()
except Exception as e:
    print(f"Configuration error: {e}")
    print("Please ensure .env file is properly configured with all required variables")
    exit(1)
