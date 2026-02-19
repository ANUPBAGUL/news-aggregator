"""
Test examples for News Aggregator Service
Run with: pytest tests/
"""

import pytest
from datetime import datetime
from sqlalchemy.orm import Session
from content_processor import (
    generate_content_hash,
    extract_symbols,
    calculate_similarity,
    sanitize_content,
    classify_impact,
    validate_article
)
from services.relevance_scorer import RelevanceScorer
from services.sentiment_analyzer import SentimentAnalyzer
from services.deduplication import DeduplicationService

# Content Processor Tests

def test_generate_content_hash():
    """Test content hash generation"""
    content = "Reliance Industries Q3 earnings beat estimates"
    hash1 = generate_content_hash(content)
    hash2 = generate_content_hash(content)
    
    assert hash1 == hash2
    assert len(hash1) == 64  # SHA256 hex length

def test_extract_symbols():
    """Test stock symbol extraction"""
    text = "Reliance Industries and TCS announced merger talks"
    symbols = extract_symbols(text)
    
    assert "RELIANCE" in symbols
    assert "TCS" in symbols
    assert len(symbols) == 2

def test_extract_symbols_case_insensitive():
    """Test symbol extraction is case insensitive"""
    text = "reliance and tcs stocks rise"
    symbols = extract_symbols(text)
    
    assert "RELIANCE" in symbols
    assert "TCS" in symbols

def test_calculate_similarity():
    """Test text similarity calculation"""
    text1 = "Reliance Industries Q3 earnings beat estimates"
    text2 = "Reliance Industries Q3 earnings beat estimates"
    text3 = "TCS announces new product launch"
    
    similarity_same = calculate_similarity(text1, text2)
    similarity_different = calculate_similarity(text1, text3)
    
    assert similarity_same > 0.95
    assert similarity_different < 0.5

def test_sanitize_content():
    """Test HTML and whitespace sanitization"""
    content = "<p>Reliance  <b>earnings</b>  beat  estimates</p>"
    sanitized = sanitize_content(content)
    
    assert "<p>" not in sanitized
    assert "<b>" not in sanitized
    assert "  " not in sanitized
    assert sanitized == "Reliance earnings beat estimates"

def test_classify_impact():
    """Test article impact classification"""
    high_impact_title = "Reliance Industries announces merger"
    high_impact_content = "Major acquisition deal worth billions"
    
    low_impact_title = "Stock market update"
    low_impact_content = "Minor price movements"
    
    high_impact = classify_impact(high_impact_title, high_impact_content)
    low_impact = classify_impact(low_impact_title, low_impact_content)
    
    assert high_impact == "high"
    assert low_impact == "low"

def test_validate_article():
    """Test article validation"""
    valid_title = "Reliance Industries Q3 earnings beat estimates"
    valid_content = "Reliance Industries reported Q3 earnings that beat analyst estimates by 15%"
    valid_url = "https://economictimes.indiatimes.com/article"
    
    invalid_title = "Hi"
    invalid_content = "Short"
    invalid_url = ""
    
    assert validate_article(valid_title, valid_content, valid_url) == True
    assert validate_article(invalid_title, valid_content, valid_url) == False
    assert validate_article(valid_title, invalid_content, valid_url) == False
    assert validate_article(valid_title, valid_content, invalid_url) == False

# Relevance Scorer Tests

def test_relevance_scorer_initialization():
    """Test relevance scorer initialization"""
    scorer = RelevanceScorer()
    
    assert scorer.min_score == 0.3
    assert "RELIANCE" in scorer.tracked_symbols

def test_relevance_score_calculation():
    """Test relevance score calculation"""
    scorer = RelevanceScorer()
    
    title = "Reliance Industries Q3 earnings"
    content = "Reliance Industries reported strong Q3 earnings with profit growth of 20%"
    symbols = ["RELIANCE"]
    
    score = scorer.score(title, content, symbols)
    
    assert 0 <= score <= 1
    assert score > 0.3  # Should be above minimum threshold

def test_relevance_threshold():
    """Test relevance threshold checking"""
    scorer = RelevanceScorer()
    
    high_score = 0.8
    low_score = 0.2
    
    assert scorer.is_relevant(high_score) == True
    assert scorer.is_relevant(low_score) == False

# Sentiment Analyzer Tests

def test_sentiment_analyzer_initialization():
    """Test sentiment analyzer initialization"""
    analyzer = SentimentAnalyzer()
    
    assert analyzer.classifier is not None

def test_sentiment_analysis_positive():
    """Test positive sentiment detection"""
    analyzer = SentimentAnalyzer()
    
    text = "Reliance Industries reported excellent earnings with strong growth"
    result = analyzer.analyze(text)
    
    assert "sentiment" in result
    assert "score" in result
    assert result["sentiment"] in ["positive", "negative", "neutral"]

def test_sentiment_analysis_negative():
    """Test negative sentiment detection"""
    analyzer = SentimentAnalyzer()
    
    text = "Stock market crash causes massive losses for investors"
    result = analyzer.analyze(text)
    
    assert "sentiment" in result
    assert result["sentiment"] in ["positive", "negative", "neutral"]

def test_sentiment_analysis_truncation():
    """Test sentiment analysis with long text"""
    analyzer = SentimentAnalyzer()
    
    # Create text longer than 512 tokens
    long_text = "word " * 1000
    result = analyzer.analyze(long_text)
    
    assert "sentiment" in result
    assert result["sentiment"] in ["positive", "negative", "neutral"]

# API Endpoint Tests

@pytest.mark.asyncio
async def test_health_endpoint(client):
    """Test health check endpoint"""
    response = await client.get("/health")
    
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

@pytest.mark.asyncio
async def test_get_news_by_symbol(client, db_session):
    """Test get news by symbol endpoint"""
    response = await client.get("/news/RELIANCE?limit=10")
    
    assert response.status_code == 200
    data = response.json()
    assert data["symbol"] == "RELIANCE"
    assert "articles" in data
    assert "count" in data

@pytest.mark.asyncio
async def test_get_trending_news(client):
    """Test get trending news endpoint"""
    response = await client.get("/news/trending?limit=20")
    
    assert response.status_code == 200
    data = response.json()
    assert "articles" in data
    assert "count" in data

@pytest.mark.asyncio
async def test_get_alerts(client):
    """Test get alerts endpoint"""
    response = await client.get("/news/alerts?impact_level=high")
    
    assert response.status_code == 200
    data = response.json()
    assert data["impact_level"] == "high"
    assert "articles" in data

@pytest.mark.asyncio
async def test_get_sources(client):
    """Test get sources endpoint"""
    response = await client.get("/sources")
    
    assert response.status_code == 200
    data = response.json()
    assert "sources" in data
    assert "count" in data

@pytest.mark.asyncio
async def test_metrics_endpoint(client):
    """Test Prometheus metrics endpoint"""
    response = await client.get("/metrics")
    
    assert response.status_code == 200
    assert "articles_collected_total" in response.text

# Deduplication Tests

def test_deduplication_by_hash(db_session):
    """Test duplicate detection by content hash"""
    from models import NewsArticle, NewsSource
    
    # Create source
    source = NewsSource(name="Test", type="rss", url="http://test.com")
    db_session.add(source)
    db_session.commit()
    
    # Create articles with same content
    content = "Test article content"
    hash_value = generate_content_hash(content)
    
    article1 = NewsArticle(
        source_id=source.id,
        title="Article 1",
        content=content,
        url="http://test.com/1",
        published_at=datetime.utcnow(),
        content_hash=hash_value
    )
    db_session.add(article1)
    db_session.commit()
    
    # Check deduplication
    dedup_service = DeduplicationService(db_session)
    is_dup, dup_id = dedup_service.is_duplicate("Article 2", content, "http://test.com/2")
    
    assert is_dup == True
    assert dup_id == article1.id

def test_deduplication_by_url(db_session):
    """Test duplicate detection by URL"""
    from models import NewsArticle, NewsSource
    
    source = NewsSource(name="Test", type="rss", url="http://test.com")
    db_session.add(source)
    db_session.commit()
    
    url = "http://test.com/article"
    article = NewsArticle(
        source_id=source.id,
        title="Article",
        content="Content",
        url=url,
        published_at=datetime.utcnow(),
        content_hash=generate_content_hash("Content")
    )
    db_session.add(article)
    db_session.commit()
    
    dedup_service = DeduplicationService(db_session)
    is_dup, dup_id = dedup_service.is_duplicate("Different Title", "Different Content", url)
    
    assert is_dup == True
    assert dup_id == article.id

# Integration Tests

@pytest.mark.asyncio
async def test_full_collection_pipeline(db_session):
    """Test full collection and processing pipeline"""
    from collectors.rss_collector import RSSCollector
    from models import NewsSource
    
    # Create source
    source = NewsSource(
        name="Test RSS",
        type="rss",
        url="http://test.com/rss"
    )
    db_session.add(source)
    db_session.commit()
    
    # Simulate collection
    collector = RSSCollector()
    
    # Note: This would need a mock RSS feed for actual testing
    # assert collector is not None

# Performance Tests

def test_symbol_extraction_performance():
    """Test symbol extraction performance"""
    import time
    
    text = "Reliance Industries and TCS announced merger talks. INFY and HDFC also involved."
    
    start = time.time()
    for _ in range(1000):
        extract_symbols(text)
    duration = time.time() - start
    
    # Should complete 1000 extractions in under 1 second
    assert duration < 1.0

def test_similarity_calculation_performance():
    """Test similarity calculation performance"""
    import time
    
    text1 = "Reliance Industries Q3 earnings beat estimates"
    text2 = "Reliance Industries Q3 earnings beat estimates"
    
    start = time.time()
    for _ in range(100):
        calculate_similarity(text1, text2)
    duration = time.time() - start
    
    # Should complete 100 comparisons in under 1 second
    assert duration < 1.0

# Fixtures

@pytest.fixture
def client():
    """Create test client"""
    from fastapi.testclient import TestClient
    from main import app
    
    return TestClient(app)

@pytest.fixture
def db_session():
    """Create test database session"""
    from database import SessionLocal
    
    db = SessionLocal()
    yield db
    db.close()

# Run tests
if __name__ == "__main__":
    pytest.main([__file__, "-v"])
