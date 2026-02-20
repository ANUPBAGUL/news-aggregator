from fastapi import FastAPI, Depends, HTTPException, WebSocket, Query, WebSocketDisconnect, Request
from fastapi.responses import JSONResponse, Response
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import List, Optional
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
import asyncio
import signal
import sys

from config import settings
from database import get_db, init_db
from models import NewsArticle, NewsSource
from logger import setup_logging, logger
from tasks import celery_app

setup_logging()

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
    yield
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

def signal_handler(sig, frame):
    logger.info("Shutdown signal received", signal=sig)
    for symbol, connections in manager.active_connections.items():
        for connection in connections:
            try:
                asyncio.create_task(connection.close())
            except:
                pass
    sys.exit(0)

@app.on_event("startup")
async def startup():
    init_db()
    logger.info("Database initialized")
    signal.signal(signal.SIGTERM, signal_handler)
    signal.signal(signal.SIGINT, signal_handler)

@app.websocket("/ws/news/{symbol}")
async def websocket_endpoint(websocket: WebSocket, symbol: str, db: Session = Depends(get_db)):
    symbol = symbol.upper()
    if symbol not in settings.TRACKED_SYMBOLS:
        await websocket.close(code=1008, reason="Invalid symbol")
        return
    
    await manager.connect(websocket, symbol)
    try:
        while True:
            data = await websocket.receive_text()
            if data == "ping":
                await websocket.send_text("pong")
            elif data == "latest":
                articles = db.query(NewsArticle).filter(
                    NewsArticle.symbols.any(symbol),
                    NewsArticle.archived == False,
                    NewsArticle.processed == True
                ).order_by(NewsArticle.published_at.desc()).limit(5).all()
                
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

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat()
    }

@app.get("/news/trending")
async def get_trending_news(
    limit: int = Query(20, le=100),
    db: Session = Depends(get_db)
):
    try:
        cutoff_time = datetime.utcnow() - timedelta(hours=24)
        
        articles = db.query(NewsArticle).filter(
            NewsArticle.published_at >= cutoff_time,
            NewsArticle.archived == False,
            NewsArticle.processed == True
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
        
        return JSONResponse(
            content=response_data,
            headers={"Cache-Control": "public, max-age=300"}
        )
    except Exception as e:
        logger.error(f"Failed to fetch trending news", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to fetch trending news")

@app.get("/news/alerts/critical")
async def get_critical_alerts(
    limit: int = Query(20, le=100),
    db: Session = Depends(get_db)
):
    try:
        articles = db.query(NewsArticle).filter(
            NewsArticle.is_critical == True,
            NewsArticle.archived == False,
            NewsArticle.processed == True
        ).order_by(
            NewsArticle.published_at.desc()
        ).limit(limit).all()
        
        return {
            "type": "critical_alerts",
            "count": len(articles),
            "articles": [
                {
                    "id": a.id,
                    "title": a.title,
                    "url": a.url,
                    "published_at": a.published_at.isoformat(),
                    "sentiment": a.sentiment,
                    "symbols": a.symbols,
                    "impact_score": a.impact_score,
                    "category": a.category,
                    "event_type": a.event_type
                }
                for a in articles
            ]
        }
    except Exception as e:
        logger.error(f"Failed to fetch critical alerts", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to fetch critical alerts")

@app.get("/news/alerts")
async def get_alerts(
    impact_level: str = Query("high"),
    limit: int = Query(20, le=100),
    db: Session = Depends(get_db)
):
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
                    "symbols": a.symbols,
                    "impact_score": a.impact_score
                }
                for a in articles
            ]
        }
    except Exception as e:
        logger.error(f"Failed to fetch alerts", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to fetch alerts")

@app.get("/news/market")
async def get_market_news(
    impact: str = Query("all"),
    limit: int = Query(20, le=100),
    db: Session = Depends(get_db)
):
    try:
        query = db.query(NewsArticle).filter(
            NewsArticle.category == 'market',
            NewsArticle.archived == False,
            NewsArticle.processed == True
        )
        
        if impact != 'all':
            query = query.filter(NewsArticle.market_impact == impact)
        
        articles = query.order_by(
            NewsArticle.published_at.desc()
        ).limit(limit).all()
        
        return {
            "category": "market",
            "impact_filter": impact,
            "count": len(articles),
            "articles": [
                {
                    "id": a.id,
                    "title": a.title,
                    "content": a.content[:200] if a.content else "",
                    "is_truncated": len(a.content or "") > 200,
                    "url": a.url,
                    "published_at": a.published_at.isoformat(),
                    "event_type": a.event_type,
                    "market_impact": a.market_impact,
                    "sentiment": a.sentiment,
                    "impact_score": a.impact_score
                }
                for a in articles
            ]
        }
    except Exception as e:
        logger.error(f"Failed to fetch market news", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to fetch market news")

@app.get("/news/{symbol}")
async def get_news_by_symbol(
    request: Request,
    symbol: str,
    limit: int = Query(20, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    try:
        sym = symbol.upper()
        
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
        
        response_data = {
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
        
        return JSONResponse(
            content=response_data,
            headers={"Cache-Control": "public, max-age=300"}
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to fetch news", symbol=symbol, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to fetch news")

@app.get("/news/trending")
async def get_trending_news(
    limit: int = Query(20, le=100),
    db: Session = Depends(get_db)
):
    try:
        cutoff_time = datetime.utcnow() - timedelta(hours=24)
        
        articles = db.query(NewsArticle).filter(
            NewsArticle.published_at >= cutoff_time,
            NewsArticle.archived == False,
            NewsArticle.processed == True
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
        
        return JSONResponse(
            content=response_data,
            headers={"Cache-Control": "public, max-age=300"}
        )
    except Exception as e:
        logger.error(f"Failed to fetch trending news", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to fetch trending news")

@app.get("/news/alerts")
async def get_alerts(
    impact_level: str = Query("high"),
    limit: int = Query(20, le=100),
    db: Session = Depends(get_db)
):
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
                    "symbols": a.symbols,
                    "impact_score": a.impact_score
                }
                for a in articles
            ]
        }
    except Exception as e:
        logger.error(f"Failed to fetch alerts", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to fetch alerts")

@app.get("/news/alerts/critical")
async def get_critical_alerts(
    limit: int = Query(20, le=100),
    db: Session = Depends(get_db)
):
    try:
        articles = db.query(NewsArticle).filter(
            NewsArticle.is_critical == True,
            NewsArticle.archived == False,
            NewsArticle.processed == True
        ).order_by(
            NewsArticle.published_at.desc()
        ).limit(limit).all()
        
        return {
            "type": "critical_alerts",
            "count": len(articles),
            "articles": [
                {
                    "id": a.id,
                    "title": a.title,
                    "url": a.url,
                    "published_at": a.published_at.isoformat(),
                    "sentiment": a.sentiment,
                    "symbols": a.symbols,
                    "impact_score": a.impact_score,
                    "category": a.category,
                    "event_type": a.event_type
                }
                for a in articles
            ]
        }
    except Exception as e:
        logger.error(f"Failed to fetch critical alerts", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to fetch critical alerts")

@app.get("/news/market")
async def get_market_news(
    impact: str = Query("all"),
    limit: int = Query(20, le=100),
    db: Session = Depends(get_db)
):
    try:
        query = db.query(NewsArticle).filter(
            NewsArticle.category == 'market',
            NewsArticle.archived == False,
            NewsArticle.processed == True
        )
        
        if impact != 'all':
            query = query.filter(NewsArticle.market_impact == impact)
        
        articles = query.order_by(
            NewsArticle.published_at.desc()
        ).limit(limit).all()
        
        return {
            "category": "market",
            "impact_filter": impact,
            "count": len(articles),
            "articles": [
                {
                    "id": a.id,
                    "title": a.title,
                    "content": a.content[:200] if a.content else "",
                    "is_truncated": len(a.content or "") > 200,
                    "url": a.url,
                    "published_at": a.published_at.isoformat(),
                    "event_type": a.event_type,
                    "market_impact": a.market_impact,
                    "sentiment": a.sentiment,
                    "impact_score": a.impact_score
                }
                for a in articles
            ]
        }
    except Exception as e:
        logger.error(f"Failed to fetch market news", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to fetch market news")

@app.get("/news/sector/{sector}")
async def get_sector_news(
    sector: str,
    limit: int = Query(20, le=100),
    db: Session = Depends(get_db)
):
    try:
        articles = db.query(NewsArticle).filter(
            NewsArticle.category == 'sector',
            NewsArticle.sector == sector.upper(),
            NewsArticle.archived == False,
            NewsArticle.processed == True
        ).order_by(
            NewsArticle.published_at.desc()
        ).limit(limit).all()
        
        return {
            "sector": sector.upper(),
            "count": len(articles),
            "articles": [
                {
                    "id": a.id,
                    "title": a.title,
                    "content": a.content[:200] if a.content else "",
                    "is_truncated": len(a.content or "") > 200,
                    "url": a.url,
                    "published_at": a.published_at.isoformat(),
                    "sentiment": a.sentiment,
                    "symbols": a.symbols,
                    "impact_score": a.impact_score
                }
                for a in articles
            ]
        }
    except Exception as e:
        logger.error(f"Failed to fetch sector news", sector=sector, error=str(e))
        raise HTTPException(status_code=500, detail="Failed to fetch sector news")

@app.get("/sources")
async def get_sources(db: Session = Depends(get_db)):
    try:
        sources = db.query(NewsSource).all()
        return {
            "count": len(sources),
            "sources": [
                {
                    "id": s.id,
                    "name": s.name,
                    "type": s.type,
                    "url": s.url,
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

@app.get("/status")
async def get_status():
    import redis
    from database import engine
    
    status = {
        "api": "ok",
        "timestamp": datetime.utcnow().isoformat(),
        "dependencies": {}
    }
    
    try:
        from sqlalchemy import text
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        status["dependencies"]["database"] = "ok"
    except Exception as e:
        status["dependencies"]["database"] = f"error: {str(e)}"
    
    try:
        r = redis.Redis.from_url(settings.REDIS_URL, socket_connect_timeout=1)
        r.ping()
        status["dependencies"]["redis"] = "ok"
    except Exception as e:
        status["dependencies"]["redis"] = f"error: {str(e)}"
    
    try:
        r = redis.Redis.from_url(settings.CELERY_BROKER_URL, socket_connect_timeout=1)
        r.ping()
        status["dependencies"]["celery_broker"] = "ok"
    except Exception as e:
        status["dependencies"]["celery_broker"] = f"error: {str(e)}"
    
    try:
        from services.sentiment_analyzer import SentimentAnalyzer
        analyzer = SentimentAnalyzer()
        status["dependencies"]["sentiment_model"] = "ok"
    except Exception as e:
        status["dependencies"]["sentiment_model"] = f"error: {str(e)}"
    
    errors = [v for v in status["dependencies"].values() if isinstance(v, str) and v.startswith("error")]
    status["overall"] = "degraded" if errors else "healthy"
    
    return status

@app.get("/metrics")
async def metrics():
    return Response(content=generate_latest(), media_type="text/plain; version=0.0.4")

@app.get("/sectors")
async def get_sectors():
    return {
        "count": len(settings.SECTORS),
        "sectors": [
            {
                "name": sector,
                "stocks_count": len(stocks)
            }
            for sector, stocks in settings.SECTORS.items()
        ]
    }

@app.get("/stocks/tracked")
async def get_tracked_stocks(db: Session = Depends(get_db)):
    try:
        stocks_data = {}
        
        for symbol in sorted(settings.TRACKED_SYMBOLS):
            articles = db.query(NewsArticle).filter(
                NewsArticle.symbols.any(symbol),
                NewsArticle.archived == False
            ).order_by(NewsArticle.published_at.desc()).limit(5).all()
            
            stocks_data[symbol] = {
                "count": len(articles),
                "articles": [
                    {
                        "title": a.title,
                        "url": a.url,
                        "published_at": a.published_at.isoformat(),
                        "sentiment": a.sentiment,
                        "impact_score": a.impact_score
                    }
                    for a in articles
                ]
            }
        
        return {
            "total_stocks": len(settings.TRACKED_SYMBOLS),
            "stocks_with_news": len([s for s in stocks_data.values() if s["count"] > 0]),
            "stocks": stocks_data
        }
    except Exception as e:
        logger.error(f"Failed to fetch tracked stocks", error=str(e))
        return {"total_stocks": 0, "stocks_with_news": 0, "stocks": {}}

@app.get("/sectors/news")
async def get_all_sectors_news(db: Session = Depends(get_db)):
    try:
        sectors_data = {}
        
        for sector in settings.SECTORS.keys():
            articles = db.query(NewsArticle).filter(
                NewsArticle.sector == sector,
                NewsArticle.archived == False
            ).order_by(NewsArticle.published_at.desc()).limit(10).all()
            
            sectors_data[sector] = {
                "count": len(articles),
                "articles": [
                    {
                        "title": a.title,
                        "url": a.url,
                        "published_at": a.published_at.isoformat(),
                        "sentiment": a.sentiment,
                        "symbols": a.symbols,
                        "impact_score": a.impact_score
                    }
                    for a in articles
                ]
            }
        
        return {
            "total_sectors": len(settings.SECTORS),
            "sectors": sectors_data
        }
    except Exception as e:
        logger.error(f"Failed to fetch sectors news", error=str(e))
        return {"total_sectors": 0, "sectors": {}}

@app.get("/sources/news")
async def get_all_sources_news(db: Session = Depends(get_db)):
    try:
        sources = db.query(NewsSource).all()
        sources_data = {}
        
        for source in sources:
            articles = db.query(NewsArticle).filter(
                NewsArticle.source_id == source.id,
                NewsArticle.archived == False
            ).order_by(NewsArticle.published_at.desc()).limit(20).all()
            
            sources_data[source.name] = {
                "count": len(articles),
                "type": source.type,
                "url": source.url,
                "articles": [
                    {
                        "title": a.title,
                        "url": a.url,
                        "published_at": a.published_at.isoformat(),
                        "sentiment": a.sentiment,
                        "symbols": a.symbols,
                        "impact_score": a.impact_score
                    }
                    for a in articles
                ]
            }
        
        return {
            "total_sources": len(sources),
            "sources": sources_data
        }
    except Exception as e:
        logger.error(f"Failed to fetch sources news", error=str(e))
        return {"total_sources": 0, "sources": {}}

@app.get("/articles/count")
async def get_articles_count(db: Session = Depends(get_db)):
    try:
        total = db.query(NewsArticle).count()
        processed = db.query(NewsArticle).filter(NewsArticle.processed == True).count()
        unprocessed = db.query(NewsArticle).filter(NewsArticle.processed == False).count()
        archived = db.query(NewsArticle).filter(NewsArticle.archived == True).count()
        
        return {
            "total": total,
            "processed": processed,
            "unprocessed": unprocessed,
            "archived": archived
        }
    except Exception as e:
        logger.error(f"Failed to get articles count", error=str(e))
        return {"total": 0, "processed": 0, "unprocessed": 0, "archived": 0}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host=settings.API_HOST, port=settings.API_PORT, reload=False)
