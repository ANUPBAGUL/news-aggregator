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
    """Extract symbols from text using multiple strategies"""
    if not text:
        return []
    
    symbols = set()
    text_upper = text.upper()
    
    # Strategy 1: Direct word matching with punctuation stripping
    words = text_upper.split()
    for word in words:
        clean_word = word.strip('.,;:!?()[]{}"\'-')
        if clean_word in settings.TRACKED_SYMBOLS:
            symbols.add(clean_word)
    
    # Strategy 2: Look for company names and map to symbols
    company_keywords = {
        'RELIANCE': ['RELIANCE', 'RIL'],
        'TCS': ['TCS', 'TATA CONSULTANCY'],
        'INFY': ['INFOSYS', 'INFY'],
        'WIPRO': ['WIPRO'],
        'HDFC': ['HDFC'],
        'HDFCBANK': ['HDFC BANK'],
        'ICICIBANK': ['ICICI', 'ICICI BANK'],
        'AXISBANK': ['AXIS', 'AXIS BANK'],
        'KOTAKBANK': ['KOTAK', 'KOTAK BANK'],
        'BAJAJFINSV': ['BAJAJ', 'BAJAJFINSV'],
        'MARUTI': ['MARUTI', 'MARUTISUZUKI'],
        'SBIN': ['SBI', 'STATE BANK'],
        'TATAMOTORS': ['TATA MOTORS', 'TATAMOTORS'],
        'TATASTEEL': ['TATA STEEL', 'TATASTEEL'],
        'SUNPHARMA': ['SUN PHARMA', 'SUNPHARMA'],
        'DRREDDY': ['DR REDDY', 'DRREDDY'],
        'CIPLA': ['CIPLA'],
        'LUPIN': ['LUPIN'],
    }
    
    for symbol, keywords in company_keywords.items():
        if symbol in settings.TRACKED_SYMBOLS:
            for keyword in keywords:
                if keyword in text_upper:
                    symbols.add(symbol)
                    break
    
    return list(symbols)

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
