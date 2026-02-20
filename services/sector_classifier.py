from config import settings

class SectorNewsClassifier:
    def __init__(self):
        self.sector_stocks = settings.SECTORS
        self.stock_to_sector = {}
        for sector, stocks in self.sector_stocks.items():
            for stock in stocks:
                self.stock_to_sector[stock.upper()] = sector
    
    def classify(self, title: str, content: str, symbols: list) -> dict:
        """Classify article as sector news if multiple stocks from same sector"""
        if not symbols:
            return {'category': 'other', 'sector': None}
        
        text = (title + " " + content).lower()
        sectors_found = {}
        
        for symbol in symbols:
            sector = self.stock_to_sector.get(symbol.upper())
            if sector:
                sectors_found[sector] = sectors_found.get(sector, 0) + 1
        
        if not sectors_found:
            return {'category': 'stock', 'sector': None}
        
        # If 2+ stocks from SAME sector, classify as sector news
        max_sector = max(sectors_found, key=sectors_found.get)
        if sectors_found[max_sector] >= 2:
            return {'category': 'sector', 'sector': max_sector}
        
        return {'category': 'stock', 'sector': None}
    
    def get_sector_keywords(self, sector: str) -> list:
        """Get keywords for a sector"""
        keywords = {
            'BANKING': ['bank', 'npa', 'credit', 'deposit', 'loan', 'rbi'],
            'IT': ['software', 'tech', 'it', 'digital', 'cloud', 'ai'],
            'AUTO': ['auto', 'vehicle', 'car', 'production', 'sales', 'export'],
            'PHARMA': ['pharma', 'drug', 'medicine', 'fda', 'clinical', 'vaccine'],
            'FMCG': ['fmcg', 'consumer', 'brand', 'retail', 'sales', 'volume'],
            'ENERGY': ['energy', 'oil', 'gas', 'power', 'renewable', 'coal'],
            'FINANCE': ['finance', 'insurance', 'investment', 'fund', 'portfolio'],
            'REALTY': ['real estate', 'property', 'housing', 'construction', 'land'],
            'METAL': ['metal', 'steel', 'aluminum', 'copper', 'mining', 'ore'],
            'CEMENT': ['cement', 'concrete', 'construction', 'infrastructure'],
        }
        return keywords.get(sector, [])
