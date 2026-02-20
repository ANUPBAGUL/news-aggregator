class AlertSystem:
    CRITICAL_KEYWORDS = {
        'CRASH': ['market crash', 'circuit breaker', 'trading halt'],
        'EMERGENCY': ['emergency', 'crisis', 'urgent'],
        'POLICY': ['rbi announces', 'sebi announces', 'policy change'],
        'MERGER': ['merger', 'acquisition', 'takeover'],
        'BANKRUPTCY': ['bankruptcy', 'insolvency', 'default'],
    }
    
    def should_alert(self, article: dict, impact_score: float) -> bool:
        """Determine if article should trigger critical alert"""
        text = (article.get('title', '') + " " + article.get('content', '')).lower()
        
        # Check critical keywords
        for keywords in self.CRITICAL_KEYWORDS.values():
            if any(kw in text for kw in keywords):
                return True
        
        # High impact + negative sentiment
        if impact_score >= 0.7 and article.get('sentiment') == 'negative':
            return True
        
        # Market news with bearish impact
        if article.get('category') == 'market' and article.get('market_impact') == 'bearish':
            if impact_score >= 0.6:
                return True
        
        return False
