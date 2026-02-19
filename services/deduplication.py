from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Optional, Tuple
from models import NewsArticle, DuplicateRecord
from content_processor import calculate_similarity, generate_content_hash
from config import settings
from logger import logger

class DeduplicationService:
    def __init__(self, db: Session):
        self.db = db
        self.similarity_threshold = settings.DEDUP_SIMILARITY_THRESHOLD
        self.time_window = settings.DEDUP_TIME_WINDOW_HOURS
    
    def is_duplicate(self, title: str, content: str, url: str) -> Tuple[bool, Optional[int]]:
        """Check if article is duplicate of existing article"""
        content_hash = generate_content_hash(content)
        
        # Check exact hash match
        existing = self.db.query(NewsArticle).filter(
            NewsArticle.content_hash == content_hash
        ).first()
        
        if existing:
            logger.info(f"Duplicate found by hash", url=url, existing_id=existing.id)
            return True, existing.id
        
        # Check URL uniqueness
        existing_url = self.db.query(NewsArticle).filter(
            NewsArticle.url == url
        ).first()
        
        if existing_url:
            logger.info(f"Duplicate found by URL", url=url, existing_id=existing_url.id)
            return True, existing_url.id
        
        # Check fuzzy similarity within time window
        cutoff_time = datetime.utcnow() - timedelta(hours=self.time_window)
        recent_articles = self.db.query(NewsArticle).filter(
            NewsArticle.collected_at >= cutoff_time,
            NewsArticle.processed == True
        ).all()
        
        for article in recent_articles:
            similarity = calculate_similarity(content, article.content)
            if similarity >= self.similarity_threshold:
                logger.info(
                    f"Duplicate found by similarity",
                    url=url,
                    existing_id=article.id,
                    similarity=similarity
                )
                self._record_duplicate(article.id, None, similarity)
                return True, article.id
        
        return False, None
    
    def _record_duplicate(self, original_id: int, duplicate_id: Optional[int], similarity: float):
        """Record duplicate relationship"""
        if duplicate_id:
            record = DuplicateRecord(
                original_article_id=original_id,
                duplicate_article_id=duplicate_id,
                similarity_score=similarity
            )
            self.db.add(record)
            self.db.commit()
    
    def cleanup_old_duplicates(self):
        """Remove old duplicate records"""
        cutoff_time = datetime.utcnow() - timedelta(hours=self.time_window)
        self.db.query(DuplicateRecord).filter(
            DuplicateRecord.detected_at < cutoff_time
        ).delete()
        self.db.commit()
        logger.info("Cleaned up old duplicate records")
