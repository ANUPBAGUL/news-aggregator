# HIGH PRIORITY FIXES

## Fix 13: Add WebSocket Endpoint

**File**: `main.py` - Add WebSocket support

```python
from fastapi import FastAPI, Depends, HTTPException, WebSocket, Query, WebSocketDisconnect
from fastapi.responses import JSONResponse, Response
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import List, Optional, Set
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
import asyncio
import json

from config import settings
from database import get_db, init_db
from models import NewsArticle, NewsSource
from logger import setup_logging, logger
from tasks import celery_app

setup_logging()

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: dict = {}
    
    async def connect(self, websocket: WebSocket, symbol: str):
        await websocket.accept()
        if symbol not in self.active_connections:
            self.active_connections[symbol] = []
        self.active_connections[symbol].append(websocket)
    
    def disconnect(self, symbol: str, websocket: WebSocket):
        if symbol in self.active_connections:
            self.active_connections[symbol].remove(websocket)
    
    async def broadcast(self, symbol: str, message: dict):
        if symbol in self.active_connections:
            for connection in self.active_connections[symbol]:
                try:
                    await connection.send_json(message)
                except Exception as e:
                    logger.warning(f"Failed to send WebSocket message", error=str(e))

manager = ConnectionManager()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown"""
    # Startup
    init_db()
    logger.info("Database initialized")
    yield
    # Shutdown
    logger.info("Application shutdown")

app = FastAPI(
    title="News Aggregator API",
    description="Production-ready news aggregator for Indian stock market",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.websocket("/ws/news/{symbol}")
async def websocket_endpoint(websocket: WebSocket, symbol: str, db: Session = Depends(get_db)):
    """WebSocket endpoint for real-time news updates"""
    symbol = symbol.upper()
    
    if symbol not in settings.TRACKED_SYMBOLS:
        await websocket.close(code=1008, reason="Invalid symbol")
        return
    
    await manager.connect(websocket, symbol)
    try:
        while True:
            # Keep connection alive
            data = await websocket.receive_text()
            
            # Handle ping/pong
            if data == "ping":
                await websocket.send_text("pong")
            elif data == "latest":
                # Send latest articles
                articles = db.query(NewsArticle).filter(
                    NewsArticle.symbols.any(symbol),
                    NewsArticle.archived == False,
                    NewsArticle.processed == True
                ).order_by(
                    NewsArticle.published_at.desc()
                ).limit(5).all()
                
                await websocket.send_json({
                    "type": "latest",
                    "symbol": symbol,
                    "articles": [
                        {
                            "id": a.id,
                            "title": a.title,
                            "url": a.url,
                            "published_at": a.published_at.isoformat(),
                            "sentiment": a.sentiment,
                            "impact_score": a.impact_score
                        }
                        for a in articles
                    ]
                })
    except WebSocketDisconnect:
        manager.disconnect(symbol, websocket)
        logger.info(f"WebSocket disconnected", symbol=symbol)
    except Exception as e:
        logger.error(f"WebSocket error", symbol=symbol, error=str(e))
        manager.disconnect(symbol, websocket)

# ... rest of endpoints ...
```

---

## Fix 14: Add Graceful Shutdown

**File**: `main.py` - Add signal handlers

```python
import signal
import sys

def signal_handler(sig, frame):
    """Handle graceful shutdown"""
    logger.info("Shutdown signal received", signal=sig)
    # Close all WebSocket connections
    for symbol, connections in manager.active_connections.items():
        for connection in connections:
            try:
                asyncio.create_task(connection.close())
            except:
                pass
    sys.exit(0)

if __name__ == "__main__":
    import uvicorn
    
    # Register signal handlers
    signal.signal(signal.SIGTERM, signal_handler)
    signal.signal(signal.SIGINT, signal_handler)
    
    uvicorn.run("main:app", host=settings.API_HOST, port=settings.API_PORT, reload=False)
```

---

## Fix 15: Add Rate Limiting

**File**: `main.py` - Add rate limiting middleware

```python
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, lambda request, exc: JSONResponse(
    status_code=429,
    content={"detail": "Rate limit exceeded"}
))

# Apply rate limiting to endpoints
@app.get("/news/{symbol}")
@limiter.limit("100/minute")
async def get_news_by_symbol(
    request: Request,
    symbol: str,
    limit: int = Query(20, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """Get news articles for a specific stock symbol"""
    # ... existing code ...
```

---

## Fix 16: Add Input Validation

**File**: `main.py` - Validate symbol parameter

```python
from fastapi import Request

@app.get("/news/{symbol}")
async def get_news_by_symbol(
    symbol: str,
    limit: int = Query(20, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """Get news articles for a specific stock symbol"""
    try:
        sym = symbol.upper()
        
        # VALIDATE symbol
        if sym not in settings.TRACKED_SYMBOLS:
            raise HTTPException(
                status_code=400,
                detail=f"Symbol {symbol} not tracked. Use /stocks/tracked to see available symbols"
            )
        
        articles = db.query(NewsArticle).filter(
            NewsArticle.symbols.any(sym),
            NewsArticle.archived == False,
            NewsArticle.processed == True
        ).order_by(
            NewsArticle.published_at.desc()
        ).offset(offset).limit(limit).all()
        
        return {
            "symbol": symbol.upper(),
            "count": len(articles),
            "articles": [
                {
                    "id": a.id,
                    "title": a.title,
                    "content": a.content[:200] if a.content else "",
                    "is_truncated": len(a.content or "") > 200,
                    "url": a.url,
                    "published_at": a.published_at.isoformat(),
                    "relevance_score": a.relevance_score,
                    "sentiment": a.sentiment,
                    "impact_level": a.impact_level,
                    "symbols": a.symbols,
                    "impact_score": a.impact_score
                }
                for a in articles
            ]
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to fetch news", symbol=symbol, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to fetch news")
```

---

## Fix 17: Add Comprehensive Health Checks

**File**: `main.py` - Improve `/status` endpoint

```python
@app.get("/status")
async def get_status():
    """Get system status including all dependencies"""
    import redis
    import psycopg2
    
    status = {
        "api": "ok",
        "timestamp": datetime.utcnow().isoformat(),
        "dependencies": {}
    }
    
    # Check database
    try:
        conn = psycopg2.connect(
            host='localhost', port=5432, database='news_aggregator',
            user='news_user', password='news_password', connect_timeout=1
        )
        conn.close()
        status["dependencies"]["database"] = "ok"
    except Exception as e:
        status["dependencies"]["database"] = f"error: {str(e)}"
    
    # Check redis
    try:
        r = redis.Redis(host='localhost', port=6379, socket_connect_timeout=1)
        r.ping()
        status["dependencies"]["redis"] = "ok"
    except Exception as e:
        status["dependencies"]["redis"] = f"error: {str(e)}"
    
    # Check Celery broker
    try:
        r = redis.Redis(host='localhost', port=6379, db=1, socket_connect_timeout=1)
        r.ping()
        status["dependencies"]["celery_broker"] = "ok"
    except Exception as e:
        status["dependencies"]["celery_broker"] = f"error: {str(e)}"
    
    # Check sentiment model
    try:
        from services.sentiment_analyzer import SentimentAnalyzer
        analyzer = SentimentAnalyzer()
        status["dependencies"]["sentiment_model"] = "ok"
    except Exception as e:
        status["dependencies"]["sentiment_model"] = f"error: {str(e)}"
    
    # Overall status
    errors = [v for v in status["dependencies"].values() if isinstance(v, str) and v.startswith("error")]
    status["overall"] = "degraded" if errors else "healthy"
    
    return status
```

---

## Fix 18: Add Cache Headers

**File**: `main.py` - Add cache control

```python
from fastapi.responses import JSONResponse

@app.get("/news/trending")
async def get_trending_news(
    limit: int = Query(20, le=100),
    db: Session = Depends(get_db)
):
    """Get trending market news"""
    try:
        cutoff_time = datetime.utcnow() - timedelta(hours=24)
        
        articles = db.query(NewsArticle).filter(
            NewsArticle.published_at >= cutoff_time,
            NewsArticle.archived == False,
            NewsArticle.processed == True,
            NewsArticle.impact_level == 'high'
        ).order_by(
            NewsArticle.relevance_score.desc()
        ).limit(limit).all()
        
        response_data = {
            "count": len(articles),
            "articles": [
                {
                    "id": a.id,
                    "title": a.title,
                    "content": a.content[:200] if a.content else "",
                    "is_truncated": len(a.content or "") > 200,
                    "url": a.url,
                    "published_at": a.published_at.isoformat(),
                    "relevance_score": a.relevance_score,
                    "sentiment": a.sentiment,
                    "symbols": a.symbols,
                    "impact_score": a.impact_score
                }
                for a in articles
            ]
        }
        
        # Add cache headers
        return JSONResponse(
            content=response_data,
            headers={
                "Cache-Control": "public, max-age=300",  # Cache for 5 minutes
                "ETag": str(hash(str(response_data)))
            }
        )
    except Exception as e:
        logger.error(f"Failed to fetch trending news", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to fetch trending news")
```

---

## Fix 19: Add Transaction Rollback Handling

**File**: `tasks.py` - Improve error handling

```python
@celery_app.task(name="process_articles", bind=True)
def process_articles(self):
    """Process and deduplicate articles"""
    try:
        from services.deduplication import DeduplicationService
        from services.sentiment_analyzer import SentimentAnalyzer
        from services.relevance_scorer import RelevanceScorer
        from services.market_classifier import MarketNewsClassifier
        from services.sector_classifier import SectorNewsClassifier
        from services.impact_scorer import ImpactScorer
        from services.alert_system import AlertSystem
        
        db = get_session()
        dedup_service = DeduplicationService(db)
        sentiment_analyzer = SentimentAnalyzer()
        relevance_scorer = RelevanceScorer()
        market_classifier = MarketNewsClassifier()
        sector_classifier = SectorNewsClassifier()
        impact_scorer = ImpactScorer()
        alert_system = AlertSystem()
        
        unprocessed = db.query(NewsArticle).filter(
            NewsArticle.processed == False
        ).limit(100).all()
        
        processed_count = 0
        for article in unprocessed:
            try:
                # Validate article has required fields
                if not article.title or not article.content:
                    logger.warning(f"Article missing required fields", article_id=article.id)
                    article.processed = True
                    db.commit()
                    continue
                
                is_dup, _ = dedup_service.is_duplicate(
                    article.title,
                    article.content,
                    article.url
                )
                
                if is_dup:
                    article.processed = True
                    db.commit()
                    continue
                
                relevance_score = relevance_scorer.score(
                    article.title,
                    article.content,
                    article.symbols
                )
                article.relevance_score = relevance_score
                
                sentiment_result = sentiment_analyzer.analyze(
                    article.title + " " + article.content
                )
                article.sentiment = sentiment_result["sentiment"]
                
                market_classification = market_classifier.classify(
                    article.title,
                    article.content,
                    article.symbols
                )
                article.category = market_classification['category']
                article.market_impact = market_classification['market_impact']
                article.event_type = market_classification.get('event_type')
                
                sector_classification = sector_classifier.classify(
                    article.title,
                    article.content,
                    article.symbols
                )
                if sector_classification['category'] == 'sector':
                    article.category = 'sector'
                    article.sector = sector_classification['sector']
                
                article_dict = {
                    'title': article.title,
                    'content': article.content,
                    'sentiment': article.sentiment,
                    'market_impact': article.market_impact,
                    'event_type': article.event_type,
                    'category': article.category,
                }
                impact_score = impact_scorer.score(article_dict)
                article.impact_score = impact_score
                
                is_critical = alert_system.should_alert(article_dict, impact_score)
                article.is_critical = is_critical
                
                article.processed = True
                db.commit()
                processed_count += 1
            except Exception as e:
                logger.warning(f"Failed to process article", article_id=article.id, error=str(e))
                db.rollback()  # ROLLBACK on error
                continue
        
        db.close()
        return {"status": "success", "articles_processed": processed_count}
    except Exception as exc:
        logger.error(f"Article processing failed", error=str(exc))
        raise
```

---

## Fix 20: Add Environment Variable Validation

**File**: `config.py` - Add validation

```python
import os
from pydantic_settings import BaseSettings
from pydantic import field_validator
from typing import List, Dict, Any

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str
    
    # Redis
    REDIS_URL: str
    
    # API
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    API_WORKERS: int = 4
    
    # Celery
    CELERY_BROKER_URL: str
    CELERY_RESULT_BACKEND: str
    
    # ... rest of settings ...
    
    @field_validator('DATABASE_URL', 'REDIS_URL', 'CELERY_BROKER_URL', 'CELERY_RESULT_BACKEND')
    @classmethod
    def validate_urls(cls, v):
        if not v:
            raise ValueError("Required environment variable not set")
        return v
    
    class Config:
        env_file = ".env"
        case_sensitive = True

# Validate on import
try:
    settings = Settings()
except Exception as e:
    print(f"Configuration error: {e}")
    print("Please ensure .env file is properly configured with all required variables")
    exit(1)
```

