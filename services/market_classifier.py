class MarketNewsClassifier:
    MARKET_KEYWORDS = {
        'RBI': ['rbi', 'reserve bank', 'repo rate', 'monetary policy'],
        'SEBI': ['sebi', 'regulation', 'compliance', 'circular'],
        'MACRO': ['gdp', 'inflation', 'budget', 'fiscal'],
        'MARKET': ['sensex', 'nifty', 'crash', 'circuit breaker', 'market close'],
    }
    
    def classify(self, title: str, content: str, symbols: list) -> dict:
        """Classify article as stock, market, or sector news"""
        if symbols:
            return {
                'category': 'stock',
                'market_impact': 'neutral',
                'event_type': None
            }
        
        text = (title + " " + content).lower()
        
        for category, keywords in self.MARKET_KEYWORDS.items():
            if any(kw in text for kw in keywords):
                return {
                    'category': 'market',
                    'event_type': category,
                    'market_impact': self._get_impact(text)
                }
        
        return {
            'category': 'other',
            'market_impact': 'neutral',
            'event_type': None
        }
    
    def _get_impact(self, text: str) -> str:
        """Determine market impact from text - IMPROVED"""
        bullish_words = ['surge', 'rally', 'gain', 'rise', 'boost', 'positive', 'strong', 'growth']
        bearish_words = ['crash', 'fall', 'decline', 'drop', 'negative', 'concern', 'weak', 'loss']
        
        bullish = sum(1 for w in bullish_words if w in text)
        bearish = sum(1 for w in bearish_words if w in text)
        
        if bullish == bearish:
            if any(word in text for word in ['but', 'however', 'despite']):
                return 'bearish' if bearish > 0 else 'neutral'
            return 'neutral'
        
        if bullish > bearish:
            return 'bullish'
        else:
            return 'bearish'
