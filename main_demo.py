from fastapi import FastAPI, Query
from fastapi.responses import Response
from datetime import datetime, timedelta
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST

from config import settings
from logger import setup_logging, logger

app = FastAPI(
    title="News Aggregator API",
    description="Production-ready news aggregator for Indian stock market",
    version="1.0.0"
)

setup_logging()

# Demo data
DEMO_ARTICLES = [
    {
        "id": 1,
        "title": "Reliance Industries Q3 earnings beat estimates",
        "content": "Reliance Industries reported strong Q3 earnings with revenue growth of 15%...",
        "url": "https://example.com/news/1",
        "published_at": datetime.utcnow().isoformat(),
        "relevance_score": 0.92,
        "sentiment": "positive",
        "impact_level": "high",
        "symbols": ["RELIANCE"],
        "impact_score": 0.85
    },
    {
        "id": 2,
        "title": "TCS announces new AI initiatives",
        "content": "Tata Consultancy Services announced major investments in AI and cloud computing...",
        "url": "https://example.com/news/2",
        "published_at": (datetime.utcnow() - timedelta(hours=2)).isoformat(),
        "relevance_score": 0.88,
        "sentiment": "positive",
        "impact_level": "high",
        "symbols": ["TCS"],
        "impact_score": 0.80
    },
    {
        "id": 3,
        "title": "INFY stock rises on strong guidance",
        "content": "Infosys stock gained 3% after the company provided strong forward guidance...",
        "url": "https://example.com/news/3",
        "published_at": (datetime.utcnow() - timedelta(hours=4)).isoformat(),
        "relevance_score": 0.85,
        "sentiment": "positive",
        "impact_level": "medium",
        "symbols": ["INFY"],
        "impact_score": 0.75
    }
]

DEMO_SOURCES = [
    {
        "id": 1,
        "name": "Economic Times",
        "type": "rss",
        "url": "https://economictimes.indiatimes.com/markets/rssfeeds/1977021501.cms",
        "is_active": True,
        "last_success": datetime.utcnow().isoformat(),
        "error_count": 0
    },
    {
        "id": 2,
        "name": "Business Standard",
        "type": "rss",
        "url": "https://www.business-standard.com/rss/markets-106.rss",
        "is_active": True,
        "last_success": datetime.utcnow().isoformat(),
        "error_count": 0
    },
    {
        "id": 3,
        "name": "Mint",
        "type": "rss",
        "url": "https://www.livemint.com/rss/markets",
        "is_active": True,
        "last_success": datetime.utcnow().isoformat(),
        "error_count": 0
    },
    {
        "id": 4,
        "name": "MoneyControl",
        "type": "rss",
        "url": "https://www.moneycontrol.com/rss/business.xml",
        "is_active": True,
        "last_success": datetime.utcnow().isoformat(),
        "error_count": 0
    }
]

@app.on_event("startup")
async def startup_event():
    """Initialize on startup"""
    logger.info("News Aggregator API started (DEMO MODE)")

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "mode": "demo",
        "timestamp": datetime.utcnow().isoformat()
    }

@app.get("/news/{symbol}")
async def get_news_by_symbol(
    symbol: str,
    limit: int = Query(20, le=100),
    offset: int = Query(0, ge=0)
):
    """Get news articles for a specific stock symbol"""
    try:
        articles = [a for a in DEMO_ARTICLES if symbol.upper() in a["symbols"]]
        articles = articles[offset:offset+limit]
        
        return {
            "symbol": symbol.upper(),
            "count": len(articles),
            "articles": articles
        }
    except Exception as e:
        logger.error(f"Failed to fetch news", symbol=symbol, error=str(e))
        return {"error": str(e)}, 500

@app.get("/news/trending")
async def get_trending_news(limit: int = Query(20, le=100)):
    """Get trending market news"""
    try:
        articles = sorted(DEMO_ARTICLES, key=lambda x: x["relevance_score"], reverse=True)
        articles = articles[:limit]
        
        return {
            "count": len(articles),
            "articles": articles
        }
    except Exception as e:
        logger.error(f"Failed to fetch trending news", error=str(e))
        return {"error": str(e)}, 500

@app.get("/news/alerts")
async def get_alerts(
    impact_level: str = Query("high"),
    limit: int = Query(20, le=100)
):
    """Get high-impact news alerts"""
    try:
        articles = [a for a in DEMO_ARTICLES if a["impact_level"] == impact_level]
        articles = articles[:limit]
        
        return {
            "impact_level": impact_level,
            "count": len(articles),
            "articles": articles
        }
    except Exception as e:
        logger.error(f"Failed to fetch alerts", error=str(e))
        return {"error": str(e)}, 500

@app.get("/news/alerts/critical")
async def get_critical_alerts(limit: int = Query(20, le=100)):
    """Get critical alerts only"""
    try:
        articles = [a for a in DEMO_ARTICLES if a["impact_score"] >= 0.8]
        articles = articles[:limit]
        
        return {
            "type": "critical_alerts",
            "count": len(articles),
            "articles": articles
        }
    except Exception as e:
        logger.error(f"Failed to fetch critical alerts", error=str(e))
        return {"error": str(e)}, 500

@app.get("/sources")
async def get_sources():
    """Get all news sources"""
    try:
        return {
            "count": len(DEMO_SOURCES),
            "sources": DEMO_SOURCES
        }
    except Exception as e:
        logger.error(f"Failed to fetch sources", error=str(e))
        return {"error": str(e)}, 500

@app.get("/metrics")
async def metrics():
    """Prometheus metrics endpoint"""
    return Response(content=generate_latest(), media_type="text/plain; version=0.0.4")

if __name__ == "__main__":
    import uvicorn
    print("\n" + "="*60)
    print("NEWS AGGREGATOR API - DEMO MODE")
    print("="*60)
    print("\nStarting API server on http://localhost:8000")
    print("API Docs: http://localhost:8000/docs")
    print("\nTest endpoints:")
    print("  curl http://localhost:8000/health")
    print("  curl http://localhost:8000/sources")
    print("  curl http://localhost:8000/news/RELIANCE")
    print("  curl http://localhost:8000/news/trending")
    print("  curl http://localhost:8000/news/alerts/critical")
    print("\n" + "="*60 + "\n")
    
    uvicorn.run(app, host="0.0.0.0", port=8000)
