from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, Float, ARRAY, JSON, ForeignKey, Index, UniqueConstraint
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class NewsSource(Base):
    __tablename__ = "news_sources"
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    type = Column(String(20), nullable=False)  # 'rss', 'scrape', 'api'
    url = Column(String(500), nullable=False)
    is_active = Column(Boolean, default=True)
    last_success = Column(DateTime)
    error_count = Column(Integer, default=0)
    config = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    articles = relationship("NewsArticle", back_populates="source")

class NewsArticle(Base):
    __tablename__ = "news_articles"
    
    id = Column(Integer, primary_key=True)
    source_id = Column(Integer, ForeignKey("news_sources.id"), nullable=False)
    title = Column(String(500), nullable=False)
    content = Column(Text)
    url = Column(String(500), unique=True, nullable=False)
    published_at = Column(DateTime, nullable=False)
    collected_at = Column(DateTime, default=datetime.utcnow)
    content_hash = Column(String(64), unique=True)
    symbols = Column(ARRAY(String), default=[])
    relevance_score = Column(Float)
    impact_level = Column(String(10))  # 'high', 'medium', 'low'
    sentiment = Column(String(10))  # 'positive', 'negative', 'neutral'
    processed = Column(Boolean, default=False)
    archived = Column(Boolean, default=False)
    category = Column(String(50), default='stock')  # 'stock', 'market', 'sector'
    market_impact = Column(String(20))  # 'bullish', 'bearish', 'neutral'
    event_type = Column(String(50))  # 'EARNINGS', 'REGULATORY', etc.
    sector = Column(String(50))  # 'BANKING', 'IT', 'AUTO', 'PHARMA', etc.
    is_critical = Column(Boolean, default=False)  # Critical alert flag
    impact_score = Column(Float, default=0.0)  # 0-1 impact score
    created_at = Column(DateTime, default=datetime.utcnow)
    
    source = relationship("NewsSource", back_populates="articles")
    
    __table_args__ = (
        Index("idx_symbols", "symbols", postgresql_using="gin"),
        Index("idx_published_at", "published_at"),
        Index("idx_collected_at", "collected_at"),
        Index("idx_processed", "processed"),
    )

class DuplicateRecord(Base):
    __tablename__ = "duplicate_records"
    
    id = Column(Integer, primary_key=True)
    original_article_id = Column(Integer, ForeignKey("news_articles.id"))
    duplicate_article_id = Column(Integer, ForeignKey("news_articles.id"))
    similarity_score = Column(Float)
    detected_at = Column(DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        UniqueConstraint("original_article_id", "duplicate_article_id", name="uq_duplicate_pair"),
    )

class SourceHealth(Base):
    __tablename__ = "source_health"
    
    id = Column(Integer, primary_key=True)
    source_id = Column(Integer, ForeignKey("news_sources.id"), nullable=False)
    status = Column(String(20))  # 'healthy', 'degraded', 'failed'
    last_check = Column(DateTime, default=datetime.utcnow)
    error_message = Column(Text)
    response_time_ms = Column(Integer)
    articles_collected = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
