class ImpactScorer:
    def score(self, article: dict) -> float:
        """Calculate impact score (0-1) based on article attributes"""
        score = 0.0
        
        # Event type weight - COMPREHENSIVE
        event_weights = {
            'REGULATORY': 0.9,
            'MACRO': 0.8,
            'MERGER': 0.85,
            'ACQUISITION': 0.85,
            'EARNINGS': 0.6,
            'RBI': 0.85,
            'SEBI': 0.8,
            'MARKET': 0.75,
            'IPO': 0.8,
            'DELISTING': 0.9,
            'DIVIDEND': 0.5,
            'SPLIT': 0.5,
            'BANKRUPTCY': 0.95,
            'INSOLVENCY': 0.9,
            'FRAUD': 0.95,
            'SUSPENSION': 0.85,
        }
        score += event_weights.get(article.get('event_type'), 0.2)
        
        # Sentiment impact
        if article.get('sentiment') == 'negative':
            score += 0.15
        elif article.get('sentiment') == 'positive':
            score += 0.05
        
        # Market impact
        if article.get('market_impact') == 'bearish':
            score += 0.1
        elif article.get('market_impact') == 'bullish':
            score += 0.05
        
        # Category weight
        if article.get('category') == 'market':
            score += 0.1
        elif article.get('category') == 'sector':
            score += 0.05
        
        return min(score, 1.0)
