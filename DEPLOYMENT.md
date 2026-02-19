# Deployment Guide

## Local Development

```bash
# Setup
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

# Run
python migrate.py
python main.py
celery -A tasks worker --loglevel=info
celery -A tasks beat --loglevel=info
```

## Docker Compose (Recommended for Testing)

```bash
# Start all services
docker-compose up -d

# Initialize database
docker-compose exec api python migrate.py

# View logs
docker-compose logs -f api
docker-compose logs -f celery_worker

# Stop services
docker-compose down
```

## Production Deployment

### 1. Environment Setup

Create `.env` with production values:
```bash
DATABASE_URL=postgresql://user:password@prod-db.example.com:5432/news_aggregator
REDIS_URL=redis://prod-redis.example.com:6379/0
CELERY_BROKER_URL=redis://prod-redis.example.com:6379/1
CELERY_RESULT_BACKEND=redis://prod-redis.example.com:6379/2

API_HOST=0.0.0.0
API_PORT=8000
API_WORKERS=8

LOG_LEVEL=INFO
```

### 2. Database Setup

```bash
# Create PostgreSQL database
createdb -U postgres news_aggregator

# Run migrations
python migrate.py

# Verify
psql -U postgres -d news_aggregator -c "SELECT COUNT(*) FROM news_sources;"
```

### 3. Kubernetes Deployment

Create `k8s/deployment.yaml`:
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: news-aggregator-api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: news-aggregator-api
  template:
    metadata:
      labels:
        app: news-aggregator-api
    spec:
      containers:
      - name: api
        image: news-aggregator:latest
        ports:
        - containerPort: 8000
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: news-aggregator-secrets
              key: database-url
        - name: REDIS_URL
          valueFrom:
            secretKeyRef:
              name: news-aggregator-secrets
              key: redis-url
        resources:
          requests:
            memory: "256Mi"
            cpu: "250m"
          limits:
            memory: "512Mi"
            cpu: "500m"
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 10
          periodSeconds: 5

---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: news-aggregator-worker
spec:
  replicas: 2
  selector:
    matchLabels:
      app: news-aggregator-worker
  template:
    metadata:
      labels:
        app: news-aggregator-worker
    spec:
      containers:
      - name: worker
        image: news-aggregator:latest
        command: ["celery", "-A", "tasks", "worker", "--loglevel=info"]
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: news-aggregator-secrets
              key: database-url
        - name: REDIS_URL
          valueFrom:
            secretKeyRef:
              name: news-aggregator-secrets
              key: redis-url
        resources:
          requests:
            memory: "512Mi"
            cpu: "500m"
          limits:
            memory: "1Gi"
            cpu: "1000m"

---
apiVersion: v1
kind: Service
metadata:
  name: news-aggregator-api
spec:
  selector:
    app: news-aggregator-api
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8000
  type: LoadBalancer
```

Deploy:
```bash
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/secrets.yaml
```

### 4. Docker Build

```bash
# Build image
docker build -t news-aggregator:latest .

# Push to registry
docker tag news-aggregator:latest myregistry.azurecr.io/news-aggregator:latest
docker push myregistry.azurecr.io/news-aggregator:latest
```

### 5. Systemd Service (Linux)

Create `/etc/systemd/system/news-aggregator.service`:
```ini
[Unit]
Description=News Aggregator Service
After=network.target postgresql.service redis.service

[Service]
Type=notify
User=news-aggregator
WorkingDirectory=/opt/news-aggregator
Environment="PATH=/opt/news-aggregator/venv/bin"
ExecStart=/opt/news-aggregator/venv/bin/python main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable news-aggregator
sudo systemctl start news-aggregator
```

### 6. Nginx Reverse Proxy

```nginx
upstream news_aggregator {
    server localhost:8000;
}

server {
    listen 80;
    server_name news-api.example.com;
    
    # Redirect to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name news-api.example.com;
    
    ssl_certificate /etc/letsencrypt/live/news-api.example.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/news-api.example.com/privkey.pem;
    
    # Security headers
    add_header Strict-Transport-Security "max-age=31536000" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-Frame-Options "DENY" always;
    
    # Rate limiting
    limit_req_zone $binary_remote_addr zone=api_limit:10m rate=100r/m;
    limit_req zone=api_limit burst=200 nodelay;
    
    location / {
        proxy_pass http://news_aggregator;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # WebSocket support
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
    
    location /metrics {
        # Restrict metrics to internal network
        allow 10.0.0.0/8;
        deny all;
        proxy_pass http://news_aggregator;
    }
}
```

### 7. Monitoring Setup

**Prometheus** (`prometheus.yml`):
```yaml
global:
  scrape_interval: 15s

scrape_configs:
  - job_name: 'news-aggregator'
    static_configs:
      - targets: ['localhost:9090']
    metrics_path: '/metrics'
```

**Grafana Dashboard**:
```json
{
  "dashboard": {
    "title": "News Aggregator",
    "panels": [
      {
        "title": "Articles Collected",
        "targets": [
          {"expr": "rate(articles_collected_total[5m])"}
        ]
      },
      {
        "title": "Collection Errors",
        "targets": [
          {"expr": "rate(collection_errors_total[5m])"}
        ]
      },
      {
        "title": "Processing Duration",
        "targets": [
          {"expr": "histogram_quantile(0.95, processing_duration_seconds)"}
        ]
      }
    ]
  }
}
```

### 8. Backup Strategy

**Database Backup**:
```bash
#!/bin/bash
# backup.sh
BACKUP_DIR="/backups/news-aggregator"
DATE=$(date +%Y%m%d_%H%M%S)

pg_dump -U news_user news_aggregator | gzip > $BACKUP_DIR/db_$DATE.sql.gz

# Keep only last 30 days
find $BACKUP_DIR -name "db_*.sql.gz" -mtime +30 -delete
```

Schedule with cron:
```bash
0 2 * * * /opt/news-aggregator/backup.sh
```

### 9. Health Checks

```bash
#!/bin/bash
# health_check.sh

# API health
curl -f http://localhost:8000/health || exit 1

# Database connectivity
psql -U news_user -d news_aggregator -c "SELECT 1" || exit 1

# Redis connectivity
redis-cli ping || exit 1

# Celery worker status
celery -A tasks inspect active || exit 1

echo "All health checks passed"
```

### 10. Scaling Considerations

**Horizontal Scaling**:
- Run multiple API instances behind load balancer
- Scale Celery workers based on queue depth
- Use managed PostgreSQL for high availability
- Use Redis Cluster for distributed caching

**Vertical Scaling**:
- Increase API workers: `API_WORKERS=16`
- Increase Celery concurrency: `celery -A tasks worker -c 16`
- Increase database connection pool: `pool_size=50`

**Performance Tuning**:
```python
# In config.py
SQLALCHEMY_POOL_SIZE = 50
SQLALCHEMY_MAX_OVERFLOW = 100
SQLALCHEMY_POOL_RECYCLE = 3600
SQLALCHEMY_ECHO = False
```

### 11. Disaster Recovery

**RTO/RPO Targets**:
- Recovery Time Objective: 1 hour
- Recovery Point Objective: 15 minutes

**Backup Verification**:
```bash
# Test restore
pg_restore -U news_user -d news_aggregator_test /backups/db_latest.sql.gz
```

**Failover Procedure**:
1. Promote standby database
2. Update connection strings
3. Restart API and workers
4. Verify data consistency

### 12. Security Hardening

```bash
# Update system
sudo apt-get update && sudo apt-get upgrade -y

# Configure firewall
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable

# Set file permissions
chmod 600 .env
chmod 700 /opt/news-aggregator

# Use secrets management
# AWS Secrets Manager, HashiCorp Vault, etc.
```

### 13. Monitoring & Alerting

**Alert Rules** (`alerts.yml`):
```yaml
groups:
  - name: news_aggregator
    rules:
      - alert: HighErrorRate
        expr: rate(collection_errors_total[5m]) > 0.05
        for: 5m
        annotations:
          summary: "High error rate in news collection"
      
      - alert: ServiceDown
        expr: up{job="news-aggregator"} == 0
        for: 1m
        annotations:
          summary: "News aggregator service is down"
      
      - alert: HighLatency
        expr: histogram_quantile(0.95, collection_duration_seconds) > 30
        for: 5m
        annotations:
          summary: "High collection latency"
```

## Troubleshooting

### Service won't start
```bash
# Check logs
journalctl -u news-aggregator -n 50

# Verify database connection
psql -U news_user -d news_aggregator -c "SELECT 1"

# Check Redis
redis-cli ping
```

### High memory usage
```bash
# Check process memory
ps aux | grep python

# Reduce article retention
# Edit config.py: ARTICLE_RETENTION_HOURS = 24

# Restart service
systemctl restart news-aggregator
```

### Slow queries
```bash
# Enable query logging
# In PostgreSQL: log_min_duration_statement = 1000

# Check slow queries
SELECT query, mean_time FROM pg_stat_statements ORDER BY mean_time DESC LIMIT 10;
```

## Maintenance

**Weekly**:
- Check disk space
- Review error logs
- Verify backups

**Monthly**:
- Update dependencies
- Review performance metrics
- Optimize database indexes

**Quarterly**:
- Security audit
- Disaster recovery drill
- Capacity planning
