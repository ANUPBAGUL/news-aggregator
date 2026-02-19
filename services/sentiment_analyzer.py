from transformers import pipeline
from typing import Dict, Any
from logger import logger

class SentimentAnalyzer:
    def __init__(self):
        try:
            self.classifier = pipeline(
                "sentiment-analysis",
                model="distilbert-base-uncased-finetuned-sst-2-english",
                device=-1  # CPU
            )
        except Exception as e:
            logger.error(f"Failed to load sentiment model", error=str(e))
            self.classifier = None
    
    def analyze(self, text: str) -> Dict[str, Any]:
        """Analyze sentiment of text"""
        if not self.classifier:
            return {"label": "NEUTRAL", "score": 0.5}
        
        try:
            # Truncate to 512 tokens for BERT
            text = text[:512]
            result = self.classifier(text)[0]
            
            label_map = {
                "POSITIVE": "positive",
                "NEGATIVE": "negative",
                "NEUTRAL": "neutral"
            }
            
            return {
                "sentiment": label_map.get(result["label"], "neutral"),
                "score": result["score"]
            }
        except Exception as e:
            logger.warning(f"Sentiment analysis failed", error=str(e))
            return {"sentiment": "neutral", "score": 0.5}
