import hashlib
import re
from typing import List, Set
from difflib import SequenceMatcher
from config import settings
from logger import logger

def generate_content_hash(content: str) -> str:
    """Generate SHA256 hash of content"""
    return hashlib.sha256(content.encode()).hexdigest()

def extract_symbols(text: str) -> List[str]:
    """Fast symbol extraction using set lookup"""
    words = text.upper().split()
    return [w for w in words if w in settings.TRACKED_SYMBOLS]

def calculate_similarity(text1: str, text2: str) -> float:
    """Calculate similarity between two texts using SequenceMatcher"""
    return SequenceMatcher(None, text1.lower(), text2.lower()).ratio()

def sanitize_content(content: str) -> str:
    """Sanitize HTML and special characters from content"""
    # Remove HTML tags
    content = re.sub(r'<[^>]+>', '', content)
    # Remove extra whitespace
    content = re.sub(r'\s+', ' ', content).strip()
    return content

def classify_impact(title: str, content: str) -> str:
    """Classify article impact level based on keywords"""
    high_impact_keywords = [
        'merger', 'acquisition', 'bankruptcy', 'ipo', 'delisting',
        'regulatory', 'ban', 'suspension', 'fraud', 'scam',
        'earnings', 'profit', 'loss', 'dividend', 'split'
    ]
    
    text = (title + " " + content).lower()
    
    for keyword in high_impact_keywords:
        if keyword in text:
            return 'high'
    
    return 'medium' if len(content) > 500 else 'low'

def validate_article(title: str, content: str, url: str) -> bool:
    """Validate article has minimum required content"""
    return bool(title and len(title) > 10 and content and len(content) > 50 and url)
