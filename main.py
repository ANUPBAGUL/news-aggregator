from fastapi import FastAPI, Depends, HTTPException, WebSocket, Query
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import List, Optional
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
from fastapi.responses import Response

from config import settings
from database import get_db, init_db
from models import NewsArticle, NewsSource
from logger import setup_logging, logger
from tasks import celery_app

app = FastAPI(
    title="News Aggregator API",
    description="Production-ready news aggregator for Indian stock market",
    version="1.0.0"
)

setup_logging()

@app.on_event("startup")
async def startup_event():
    """Initialize database and start background tasks"""
    init_db()
    logger.info("Database initialized")
    
    # Schedule periodic tasks
    from celery.schedules import schedule
    celery_app.conf.beat_schedule = {
        'collect-rss-feeds': {
            'task': 'collect_rss_feeds',
            'schedule': settings.RSS_INTERVAL,
        },
        'process-articles': {
            'task': 'process_articles',
            'schedule': 60,
        },
        'cleanup-old-articles': {
            'task': 'cleanup_old_articles',
            'schedule': settings.CLEANUP_INTERVAL,
        },
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat()
    }

@app.get("/news/{symbol}")
async def get_news_by_symbol(
    symbol: str,
    limit: int = Query(20, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """Get news articles for a specific stock symbol"""
    try:
        articles = db.query(NewsArticle).filter(
            NewsArticle.symbols.contains([symbol.upper()]),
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
                    "content": a.content[:200],
                    "url": a.url,
                    "published_at": a.published_at.isoformat(),
                    "relevance_score": a.relevance_score,
                    "sentiment": a.sentiment,
                    "impact_level": a.impact_level,
                    "symbols": a.symbols
                }
                for a in articles
            ]
        }
    except Exception as e:
        logger.error(f"Failed to fetch news", symbol=symbol, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to fetch news")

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
        
        return {
            "count": len(articles),
            "articles": [
                {
                    "id": a.id,
                    "title": a.title,
                    "content": a.content[:200],
                    "url": a.url,
                    "published_at": a.published_at.isoformat(),
                    "relevance_score": a.relevance_score,
                    "sentiment": a.sentiment,
                    "symbols": a.symbols
                }
                for a in articles
            ]
        }
    except Exception as e:
        logger.error(f"Failed to fetch trending news", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to fetch trending news")

@app.get("/news/alerts")
async def get_alerts(
    impact_level: str = Query("high"),
    limit: int = Query(20, le=100),
    db: Session = Depends(get_db)
):
    """Get high-impact news alerts"""
    try:
        cutoff_time = datetime.utcnow() - timedelta(hours=24)
        
        articles = db.query(NewsArticle).filter(
            NewsArticle.published_at >= cutoff_time,
            NewsArticle.archived == False,
            NewsArticle.processed == True,
            NewsArticle.impact_level == impact_level
        ).order_by(
            NewsArticle.published_at.desc()
        ).limit(limit).all()
        
        return {
            "impact_level": impact_level,
            "count": len(articles),
            "articles": [
                {
                    "id": a.id,
                    "title": a.title,
                    "url": a.url,
                    "published_at": a.published_at.isoformat(),
                    "sentiment": a.sentiment,
                    "symbols": a.symbols
                }
                for a in articles
            ]
        }
    except Exception as e:
        logger.error(f"Failed to fetch alerts", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to fetch alerts")

@app.get("/sources")
async def get_sources(db: Session = Depends(get_db)):
    """Get all news sources and their status"""
    try:
        sources = db.query(NewsSource).all()
        
        return {
            "count": len(sources),
            "sources": [
                {
                    "id": s.id,
                    "name": s.name,
                    "type": s.type,
                    "is_active": s.is_active,
                    "last_success": s.last_success.isoformat() if s.last_success else None,
                    "error_count": s.error_count
                }
                for s in sources
            ]
        }
    except Exception as e:
        logger.error(f"Failed to fetch sources", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to fetch sources")

@app.get("/metrics")
async def metrics():
    """Prometheus metrics endpoint"""
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

@app.websocket("/ws/news/{symbol}")
async def websocket_news(websocket: WebSocket, symbol: str, db: Session = Depends(get_db)):
    """WebSocket endpoint for real-time news updates"""
    await websocket.accept()
    try:
        while True:
            # Send latest articles for symbol every 30 seconds
            articles = db.query(NewsArticle).filter(
                NewsArticle.symbols.contains([symbol.upper()]),
                NewsArticle.archived == False
            ).order_by(
                NewsArticle.published_at.desc()
            ).limit(5).all()
            
            await websocket.send_json({
                "symbol": symbol.upper(),
                "articles": [
                    {
                        "id": a.id,
                        "title": a.title,
                        "published_at": a.published_at.isoformat(),
                        "sentiment": a.sentiment
                    }
                    for a in articles
                ]
            })
            
            import asyncio
            await asyncio.sleep(30)
    except Exception as e:
        logger.error(f"WebSocket error", symbol=symbol, error=str(e))
        await websocket.close()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host=settings.API_HOST,
        port=settings.API_PORT,
        workers=settings.API_WORKERS
    )
