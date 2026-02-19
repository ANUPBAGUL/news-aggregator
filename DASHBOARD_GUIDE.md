# Dashboard Guide

## Quick Start

### 1. Start the News Aggregator API
```bash
docker-compose up -d
# or
python main.py
```

### 2. Serve the Dashboard
```bash
python serve_dashboard.py
```

### 3. Open in Browser
```
http://localhost:8080
```

## Features

### Real-Time Metrics
- **Total Articles**: Count of articles collected in last 24 hours
- **Active Sources**: Number of active news sources
- **Trending Now**: High-impact articles count

### Tabs
- **Trending**: Most relevant articles across all sources
- **RELIANCE**: Latest news for RELIANCE stock
- **TCS**: Latest news for TCS stock
- **INFY**: Latest news for INFY stock
- **Sources**: Status of all news sources

### Article Information
Each article shows:
- Title
- Publication date
- Sentiment (positive/negative/neutral)
- Impact level (high/medium/low)
- Relevance score (0-100%)
- Related stock symbols

### Auto-Refresh
Dashboard automatically refreshes every 30 seconds to show latest data.

## Customization

### Add More Symbols
Edit the tabs section in `dashboard.html`:
```html
<button class="tab" onclick="switchTab('hdfc')">HDFC</button>
<button class="tab" onclick="switchTab('icicibank')">ICICIBANK</button>
```

### Change Refresh Interval
Edit the last line in `dashboard.html`:
```javascript
setInterval(refreshData, 30000);  // Change 30000 to desired milliseconds
```

### Change API URL
Edit the API_URL in `dashboard.html`:
```javascript
const API_URL = 'http://localhost:8000';  // Change if API is on different host
```

## Troubleshooting

### Dashboard shows "Service Offline"
- Make sure the news aggregator API is running on http://localhost:8000
- Check if Docker containers are running: `docker-compose ps`

### No articles showing
- Wait a few minutes for the system to collect articles
- Check if Celery worker is running: `celery -A tasks inspect active`
- Verify database has data: `psql -U news_user -d news_aggregator -c "SELECT COUNT(*) FROM news_articles;"`

### CORS errors in browser console
- The dashboard is served from port 8080
- The API is on port 8000
- CORS headers are already configured in the API

## API Endpoints Used

The dashboard calls these endpoints:
- `GET /health` - Check service status
- `GET /news/trending?limit=10` - Get trending articles
- `GET /news/{symbol}?limit=10` - Get articles for specific stock
- `GET /sources` - Get all sources and their status

## Performance

- Dashboard loads in < 1 second
- Auto-refresh every 30 seconds
- Minimal bandwidth usage
- Works on all modern browsers

## Browser Support

- Chrome/Edge 90+
- Firefox 88+
- Safari 14+
- Mobile browsers supported

---

**Enjoy your dashboard!** 📊
