# Integration Guide

## Using News Aggregator with Your Trading System

### 1. Python Client Library

```python
import requests
from typing import List, Dict, Any
from datetime import datetime

class NewsAggregatorClient:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
    
    def get_news_by_symbol(self, symbol: str, limit: int = 20) -> List[Dict[str, Any]]:
        """Get news articles for a stock symbol"""
        response = requests.get(
            f"{self.base_url}/news/{symbol}",
            params={"limit": limit}
        )
        return response.json()["articles"]
    
    def get_trending_news(self, limit: int = 20) -> List[Dict[str, Any]]:
        """Get trending market news"""
        response = requests.get(
            f"{self.base_url}/news/trending",
            params={"limit": limit}
        )
        return response.json()["articles"]
    
    def get_alerts(self, impact_level: str = "high") -> List[Dict[str, Any]]:
        """Get high-impact news alerts"""
        response = requests.get(
            f"{self.base_url}/news/alerts",
            params={"impact_level": impact_level}
        )
        return response.json()["articles"]
    
    def get_sources(self) -> Dict[str, Any]:
        """Get all news sources and their status"""
        response = requests.get(f"{self.base_url}/sources")
        return response.json()

# Usage
client = NewsAggregatorClient()

# Get news for your portfolio
portfolio = ["RELIANCE", "TCS", "INFY"]
for symbol in portfolio:
    articles = client.get_news_by_symbol(symbol, limit=5)
    print(f"\n{symbol}: {len(articles)} articles")
    for article in articles:
        print(f"  - {article['title']}")
        print(f"    Sentiment: {article['sentiment']}, Impact: {article['impact_level']}")
```

### 2. Trading Algorithm Integration

```python
from news_client import NewsAggregatorClient
from datetime import datetime, timedelta

class NewsAwareTrader:
    def __init__(self):
        self.news_client = NewsAggregatorClient()
        self.sentiment_weights = {
            "positive": 1.0,
            "neutral": 0.0,
            "negative": -1.0
        }
        self.impact_weights = {
            "high": 1.0,
            "medium": 0.5,
            "low": 0.2
        }
    
    def calculate_news_score(self, symbol: str) -> float:
        """Calculate sentiment score from recent news"""
        articles = self.news_client.get_news_by_symbol(symbol, limit=20)
        
        if not articles:
            return 0.0
        
        total_score = 0.0
        for article in articles:
            sentiment_score = self.sentiment_weights.get(article["sentiment"], 0)
            impact_score = self.impact_weights.get(article["impact_level"], 0)
            total_score += sentiment_score * impact_score
        
        return total_score / len(articles)
    
    def should_buy(self, symbol: str, threshold: float = 0.5) -> bool:
        """Determine if we should buy based on news sentiment"""
        news_score = self.calculate_news_score(symbol)
        return news_score > threshold
    
    def should_sell(self, symbol: str, threshold: float = -0.5) -> bool:
        """Determine if we should sell based on news sentiment"""
        news_score = self.calculate_news_score(symbol)
        return news_score < threshold
    
    def get_trading_signals(self, portfolio: List[str]) -> Dict[str, str]:
        """Get trading signals for portfolio"""
        signals = {}
        for symbol in portfolio:
            if self.should_buy(symbol):
                signals[symbol] = "BUY"
            elif self.should_sell(symbol):
                signals[symbol] = "SELL"
            else:
                signals[symbol] = "HOLD"
        return signals

# Usage
trader = NewsAwareTrader()
portfolio = ["RELIANCE", "TCS", "INFY", "HDFC"]
signals = trader.get_trading_signals(portfolio)

for symbol, signal in signals.items():
    print(f"{symbol}: {signal}")
```

### 3. Real-Time WebSocket Integration

```python
import asyncio
import websockets
import json
from typing import Callable

class NewsWebSocketClient:
    def __init__(self, base_url: str = "ws://localhost:8000"):
        self.base_url = base_url
    
    async def subscribe(self, symbol: str, callback: Callable):
        """Subscribe to real-time news for a symbol"""
        uri = f"{self.base_url}/ws/news/{symbol}"
        async with websockets.connect(uri) as websocket:
            while True:
                try:
                    data = await websocket.recv()
                    articles = json.loads(data)
                    await callback(articles)
                except Exception as e:
                    print(f"WebSocket error: {e}")
                    await asyncio.sleep(5)

# Usage
async def on_news_update(articles):
    """Handle incoming news updates"""
    print(f"New articles for {articles['symbol']}: {len(articles['articles'])}")
    for article in articles['articles']:
        print(f"  - {article['title']} ({article['sentiment']})")

async def main():
    client = NewsWebSocketClient()
    
    # Subscribe to multiple symbols
    tasks = [
        client.subscribe("RELIANCE", on_news_update),
        client.subscribe("TCS", on_news_update),
        client.subscribe("INFY", on_news_update),
    ]
    
    await asyncio.gather(*tasks)

asyncio.run(main())
```

### 4. Data Pipeline Integration

```python
import pandas as pd
from news_client import NewsAggregatorClient
from datetime import datetime, timedelta

class NewsDataPipeline:
    def __init__(self):
        self.client = NewsAggregatorClient()
    
    def get_news_dataframe(self, symbol: str, days: int = 7) -> pd.DataFrame:
        """Get news as pandas DataFrame"""
        articles = self.client.get_news_by_symbol(symbol, limit=100)
        
        data = []
        for article in articles:
            data.append({
                "title": article["title"],
                "url": article["url"],
                "published_at": article["published_at"],
                "sentiment": article["sentiment"],
                "impact_level": article["impact_level"],
                "relevance_score": article["relevance_score"],
                "symbols": ",".join(article["symbols"])
            })
        
        df = pd.DataFrame(data)
        df["published_at"] = pd.to_datetime(df["published_at"])
        return df
    
    def sentiment_summary(self, symbol: str) -> Dict[str, int]:
        """Get sentiment distribution"""
        df = self.get_news_dataframe(symbol)
        return df["sentiment"].value_counts().to_dict()
    
    def impact_summary(self, symbol: str) -> Dict[str, int]:
        """Get impact level distribution"""
        df = self.get_news_dataframe(symbol)
        return df["impact_level"].value_counts().to_dict()

# Usage
pipeline = NewsDataPipeline()

# Get news as DataFrame
df = pipeline.get_news_dataframe("RELIANCE")
print(df.head())

# Analyze sentiment
sentiment = pipeline.sentiment_summary("RELIANCE")
print(f"Sentiment distribution: {sentiment}")

# Analyze impact
impact = pipeline.impact_summary("RELIANCE")
print(f"Impact distribution: {impact}")
```

### 5. Alert System Integration

```python
from news_client import NewsAggregatorClient
from datetime import datetime
import smtplib
from email.mime.text import MIMEText

class NewsAlertSystem:
    def __init__(self, email_config: Dict[str, str]):
        self.client = NewsAggregatorClient()
        self.email_config = email_config
    
    def check_alerts(self, portfolio: List[str]) -> List[Dict]:
        """Check for high-impact news"""
        alerts = self.client.get_alerts(impact_level="high")
        
        portfolio_alerts = [
            alert for alert in alerts
            if any(symbol in alert["symbols"] for symbol in portfolio)
        ]
        
        return portfolio_alerts
    
    def send_alert_email(self, alerts: List[Dict]):
        """Send email alert for high-impact news"""
        if not alerts:
            return
        
        subject = f"High-Impact News Alert: {len(alerts)} articles"
        body = "High-Impact News:\n\n"
        
        for alert in alerts:
            body += f"- {alert['title']}\n"
            body += f"  Symbols: {', '.join(alert['symbols'])}\n"
            body += f"  Sentiment: {alert['sentiment']}\n"
            body += f"  URL: {alert['url']}\n\n"
        
        # Send email (implement based on your email service)
        print(f"Alert: {subject}\n{body}")

# Usage
alert_system = NewsAlertSystem({})
portfolio = ["RELIANCE", "TCS", "INFY"]

alerts = alert_system.check_alerts(portfolio)
if alerts:
    alert_system.send_alert_email(alerts)
```

### 6. Batch Processing

```python
from news_client import NewsAggregatorClient
import time

class BatchNewsProcessor:
    def __init__(self, batch_size: int = 10):
        self.client = NewsAggregatorClient()
        self.batch_size = batch_size
    
    def process_portfolio(self, symbols: List[str], processor_func: Callable):
        """Process news for portfolio in batches"""
        for i in range(0, len(symbols), self.batch_size):
            batch = symbols[i:i + self.batch_size]
            
            for symbol in batch:
                articles = self.client.get_news_by_symbol(symbol)
                processor_func(symbol, articles)
            
            # Rate limiting
            time.sleep(1)

# Usage
def process_articles(symbol: str, articles: List[Dict]):
    """Custom processing function"""
    print(f"Processing {len(articles)} articles for {symbol}")
    # Your processing logic here

processor = BatchNewsProcessor()
portfolio = ["RELIANCE", "TCS", "INFY", "HDFC", "ICICIBANK"]
processor.process_portfolio(portfolio, process_articles)
```

## API Response Examples

### News Article Object
```json
{
  "id": 123,
  "title": "Reliance Industries Q3 earnings beat estimates",
  "content": "Reliance Industries reported Q3 earnings...",
  "url": "https://economictimes.indiatimes.com/...",
  "published_at": "2024-01-15T10:30:00",
  "relevance_score": 0.92,
  "sentiment": "positive",
  "impact_level": "high",
  "symbols": ["RELIANCE"]
}
```

### Error Handling
```python
import requests
from requests.exceptions import RequestException

try:
    response = requests.get("http://localhost:8000/news/RELIANCE")
    response.raise_for_status()
    articles = response.json()
except requests.exceptions.ConnectionError:
    print("Cannot connect to news aggregator service")
except requests.exceptions.HTTPError as e:
    print(f"HTTP error: {e.response.status_code}")
except Exception as e:
    print(f"Error: {e}")
```

## Performance Tips

1. **Cache Results**: Store API responses locally for 5 minutes
2. **Batch Requests**: Fetch news for multiple symbols in one call
3. **Use WebSocket**: For real-time updates instead of polling
4. **Filter Early**: Use relevance_score and impact_level to filter
5. **Async Processing**: Use asyncio for concurrent requests

## Monitoring Integration

```python
from prometheus_client import Counter, Histogram
import time

# Track your integration metrics
news_requests = Counter('news_requests_total', 'Total news requests')
news_latency = Histogram('news_latency_seconds', 'News API latency')

@news_latency.time()
def get_news_with_metrics(symbol: str):
    news_requests.inc()
    return client.get_news_by_symbol(symbol)
```
