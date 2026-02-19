from celery import Celery
from config import settings
from logger import logger
from database import get_session
from models import NewsArticle, NewsSource, SourceHealth
from datetime import datetime, timedelta
from sqlalchemy import and_

celery_app = Celery(
    "news_aggregator",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
)

@celery_app.task(name="collect_rss_feeds", bind=True, max_retries=3)
def collect_rss_feeds(self):
    """Collect articles from RSS feeds"""
    try:
        from collectors.rss_collector import RSSCollector
        
        db = get_session()
        collector = RSSCollector()
        
        sources = db.query(NewsSource).filter(
            NewsSource.type == "rss",
            NewsSource.is_active == True
        ).all()
        
        total_collected = 0
        for source in sources:
            try:
                result = collector.fetch_feed(source.url)
                if result["status"] == "success":
                    articles = collector.parse_entries(result["feed"], source.id)
                    total_collected += len(articles)
                    logger.info(f"Collected articles", source=source.name, count=len(articles))
            except Exception as e:
                logger.error(f"RSS collection failed", source=source.name, error=str(e))
        
        db.close()
        return {"status": "success", "articles_collected": total_collected}
    except Exception as exc:
        logger.error(f"RSS collection task failed", error=str(exc))
        raise self.retry(exc=exc, countdown=60)

@celery_app.task(name="process_articles", bind=True)
def process_articles(self):
    """Process and deduplicate articles"""
    try:
        from services.deduplication import DeduplicationService
        from services.sentiment_analyzer import SentimentAnalyzer
        from services.relevance_scorer import RelevanceScorer
        
        db = get_session()
        dedup_service = DeduplicationService(db)
        sentiment_analyzer = SentimentAnalyzer()
        relevance_scorer = RelevanceScorer()
        
        unprocessed = db.query(NewsArticle).filter(
            NewsArticle.processed == False
        ).limit(100).all()
        
        processed_count = 0
        for article in unprocessed:
            try:
                # Check for duplicates
                is_dup, _ = dedup_service.is_duplicate(
                    article.title,
                    article.content,
                    article.url
                )
                
                if is_dup:
                    article.processed = True
                    db.commit()
                    continue
                
                # Score relevance
                relevance_score = relevance_scorer.score(
                    article.title,
                    article.content,
                    article.symbols
                )
                article.relevance_score = relevance_score
                
                # Analyze sentiment
                sentiment_result = sentiment_analyzer.analyze(
                    article.title + " " + article.content
                )
                article.sentiment = sentiment_result["sentiment"]
                
                # Mark as processed
                article.processed = True
                db.commit()
                processed_count += 1
            except Exception as e:
                logger.warning(f"Failed to process article", article_id=article.id, error=str(e))
        
        db.close()
        return {"status": "success", "articles_processed": processed_count}
    except Exception as exc:
        logger.error(f"Article processing failed", error=str(exc))
        raise

@celery_app.task(name="cleanup_old_articles")
def cleanup_old_articles():
    """Archive and delete old articles"""
    try:
        db = get_session()
        cutoff_time = datetime.utcnow() - timedelta(hours=settings.ARTICLE_RETENTION_HOURS)
        
        old_articles = db.query(NewsArticle).filter(
            NewsArticle.collected_at < cutoff_time,
            NewsArticle.archived == False
        ).all()
        
        for article in old_articles:
            article.archived = True
        
        db.commit()
        logger.info(f"Archived articles", count=len(old_articles))
        
        db.close()
        return {"status": "success", "archived_count": len(old_articles)}
    except Exception as exc:
        logger.error(f"Cleanup failed", error=str(exc))
        raise
