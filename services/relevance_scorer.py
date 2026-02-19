from typing import Dict, Any
from config import settings
from logger import logger

class RelevanceScorer:
    def __init__(self):
        self.tracked_symbols = set(settings.TRACKED_SYMBOLS)
        self.min_score = settings.MIN_RELEVANCE_SCORE
    
    def score(self, title: str, content: str, symbols: list) -> float:
        """Calculate relevance score for article"""
        score = 0.0
        
        # Symbol presence (40%)
        if symbols:
            symbol_score = min(len(symbols) / len(self.tracked_symbols), 1.0)
            score += symbol_score * 0.4
        
        # Content length (20%)
        content_length_score = min(len(content) / 1000, 1.0)
        score += content_length_score * 0.2
        
        # Title quality (20%)
        title_score = min(len(title) / 100, 1.0)
        score += title_score * 0.2
        
        # Keyword presence (20%)
        keyword_score = self._keyword_score(title + " " + content)
        score += keyword_score * 0.2
        
        return min(score, 1.0)
    
    def _keyword_score(self, text: str) -> float:
        """Score based on financial keywords"""
        keywords = [
            'stock', 'share', 'price', 'market', 'trading',
            'earnings', 'profit', 'loss', 'dividend', 'ipo',
            'merger', 'acquisition', 'regulatory', 'bse', 'nse'
        ]
        
        text_lower = text.lower()
        matches = sum(1 for kw in keywords if kw in text_lower)
        
        return min(matches / len(keywords), 1.0)
    
    def is_relevant(self, score: float) -> bool:
        """Check if article meets relevance threshold"""
        return score >= self.min_score
