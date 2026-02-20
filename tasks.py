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
    broker_connection_retry_on_startup=True,
    worker_pool="solo",
    beat_schedule={
        "collect-rss-feeds": {
            "task": "tasks.collect_rss_feeds",
            "schedule": 300.0,
        },
        "process-articles": {
            "task": "tasks.process_articles",
            "schedule": 60.0,
        },
        "cleanup-old-articles": {
            "task": "tasks.cleanup_old_articles",
            "schedule": 43200.0,
        },
    }
)

@celery_app.task(name="tasks.collect_rss_feeds")
def collect_rss_feeds():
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
                    
                    for article_data in articles:
                        try:
                            existing = db.query(NewsArticle).filter(
                                NewsArticle.url == article_data["url"]
                            ).first()
                            
                            if not existing:
                                article = NewsArticle(**article_data)
                                db.add(article)
                            
                        except Exception as e:
                            logger.warning(f"Failed to save article", error=str(e))
                    
                    db.commit()
                    total_collected += len(articles)
                    logger.info(f"Collected articles", source=source.name, count=len(articles))
                    
                    source.last_success = datetime.utcnow()
                    source.error_count = 0
                    db.commit()
            except Exception as e:
                logger.error(f"RSS collection failed", source=source.name, error=str(e))
                source.error_count += 1
                db.commit()
        
        db.close()
        return {"status": "success", "articles_collected": total_collected}
    except Exception as exc:
        logger.error(f"RSS collection task failed", error=str(exc))
        raise

@celery_app.task(name="tasks.process_articles")
def process_articles():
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
                is_dup, _ = dedup_service.is_duplicate(
                    article.title,
                    article.content,
                    article.url
                )
                
                if is_dup:
                    article.processed = True
                    article.archived = True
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
                db.rollback()
                continue
        
        db.close()
        return {"status": "success", "articles_processed": processed_count}
    except Exception as exc:
        logger.error(f"Article processing failed", error=str(exc))
        raise

@celery_app.task(name="tasks.cleanup_old_articles")
def cleanup_old_articles():
    try:
        db = get_session()
        cutoff_time = datetime.utcnow() - timedelta(hours=settings.ARTICLE_RETENTION_HOURS)
        
        old_articles = db.query(NewsArticle).filter(
            NewsArticle.collected_at < cutoff_time
        ).all()
        
        deleted_count = 0
        for article in old_articles:
            db.delete(article)
            deleted_count += 1
        
        db.commit()
        logger.info(f"Deleted old articles", count=deleted_count, retention_hours=settings.ARTICLE_RETENTION_HOURS)
        
        from services.deduplication import DeduplicationService
        dedup_service = DeduplicationService(db)
        dedup_service.cleanup_old_duplicates()
        
        db.close()
        return {"status": "success", "deleted_count": deleted_count}
    except Exception as exc:
        logger.error(f"Cleanup failed", error=str(exc))
        raise
