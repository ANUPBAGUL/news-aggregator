# System Architecture & Design

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                         External Data Sources                        │
├─────────────────────────────────────────────────────────────────────┤
│  RSS Feeds          Web Pages           APIs                         │
│  ├─ Economic Times  ├─ MoneyControl     ├─ NewsAPI                  │
│  ├─ Business Std    ├─ BSE/NSE          ├─ Twitter/X                │
│  ├─ Mint            └─ Zerodha Pulse    └─ Reddit                   │
│  └─ MoneyControl                                                     │
└────────────┬──────────────────────────┬──────────────────────────────┘
             │                          │
             ▼                          ▼
┌──────────────────────────────────────────────────────────────────────┐
│                    Data Collection Layer                              │
├──────────────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐  ┌──────────────────┐  ┌──────────────────┐   │
│  │ RSS Collector   │  │ Web Scraper      │  │ API Integrator   │   │
│  ├─────────────────┤  ├──────────────────┤  ├──────────────────┤   │
│  │ • feedparser    │  │ • BeautifulSoup  │  │ • aiohttp        │   │
│  │ • aiohttp       │  │ • Playwright     │  │ • Retry logic    │   │
│  │ • Retry logic   │  │ • Proxy rotation │  │ • Rate limiting  │   │
│  │ • Error handle  │  │ • Error handle   │  │ • Error handle   │   │
│  └─────────────────┘  └──────────────────┘  └──────────────────┘   │
└────────────┬──────────────────────────┬──────────────────────────────┘
             │                          │
             └──────────────┬───────────┘
                            ▼
┌──────────────────────────────────────────────────────────────────────┐
│                  Content Processing Pipeline                          │
├──────────────────────────────────────────────────────────────────────┤
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │ 1. Validation & Sanitization                                │   │
│  │    • HTML removal  • Whitespace cleanup  • URL validation   │   │
│  └──────────────────────────────────────────────────────────────┘   │
│                            ▼                                         │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │ 2. Deduplication                                             │   │
│  │    • Content hash match  • URL uniqueness  • Fuzzy match    │   │
│  └──────────────────────────────────────────────────────────────┘   │
│                            ▼                                         │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │ 3. Feature Extraction                                        │   │
│  │    • Symbol extraction  • Keyword detection  • Metadata     │   │
│  └──────────────────────────────────────────────────────────────┘   │
│                            ▼                                         │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │ 4. NLP Processing                                            │   │
│  │    • Sentiment analysis (DistilBERT)  • Impact scoring      │   │
│  └──────────────────────────────────────────────────────────────┘   │
│                            ▼                                         │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │ 5. Relevance Scoring                                         │   │
│  │    • Symbol presence  • Content quality  • Keyword match    │   │
│  └──────────────────────────────────────────────────────────────┘   │
└────────────┬──────────────────────────────────────────────────────────┘
             │
             ▼
┌──────────────────────────────────────────────────────────────────────┐
│                    Data Storage Layer                                 │
├──────────────────────────────────────────────────────────────────────┤
│  ┌──────────────────────┐         ┌──────────────────────┐           │
│  │   PostgreSQL DB      │         │   Redis Cache        │           │
│  ├──────────────────────┤         ├──────────────────────┤           │
│  │ • news_sources       │         │ • Session data       │           │
│  │ • news_articles      │         │ • Queue data         │           │
│  │ • duplicate_records  │         │ • Cached results     │           │
│  │ • source_health      │         │ • Rate limits        │           │
│  └──────────────────────┘         └──────────────────────┘           │
└────────────┬──────────────────────────┬──────────────────────────────┘
             │                          │
             └──────────────┬───────────┘
                            ▼
┌──────────────────────────────────────────────────────────────────────┐
│                    API & Presentation Layer                           │
├──────────────────────────────────────────────────────────────────────┤
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │                    FastAPI Application                       │   │
│  ├──────────────────────────────────────────────────────────────┤   │
│  │  REST Endpoints:                                             │   │
│  │  • GET /news/{symbol}      - News by stock                  │   │
│  │  • GET /news/trending      - Trending news                 │   │
│  │  • GET /news/alerts        - High-impact alerts            │   │
│  │  • GET /sources            - Source status                 │   │
│  │  • GET /health             - Health check                  │   │
│  │  • GET /metrics            - Prometheus metrics            │   │
│  │                                                              │   │
│  │  WebSocket Endpoints:                                        │   │
│  │  • WS /ws/news/{symbol}    - Real-time updates             │   │
│  └──────────────────────────────────────────────────────────────┘   │
└────────────┬──────────────────────────────────────────────────────────┘
             │
             ▼
┌──────────────────────────────────────────────────────────────────────┐
│                    Client Applications                                │
├──────────────────────────────────────────────────────────────────────┤
│  • Trading Algorithms  • Dashboards  • Mobile Apps  • Integrations  │
└──────────────────────────────────────────────────────────────────────┘
```

## Component Interaction Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                         Scheduler (Celery Beat)                      │
│  • Triggers collection every 5 minutes                              │
│  • Triggers processing every 1 minute                               │
│  • Triggers cleanup every 1 hour                                    │
└────────────┬──────────────────────────────────────────────────────────┘
             │
    ┌────────┴────────┬────────────┬────────────┐
    │                 │            │            │
    ▼                 ▼            ▼            ▼
┌─────────┐    ┌──────────┐  ┌──────────┐  ┌──────────┐
│ Collect │    │ Process  │  │ Cleanup  │  │ Monitor  │
│  Task   │    │  Task    │  │  Task    │  │  Task    │
└────┬────┘    └────┬─────┘  └────┬─────┘  └────┬─────┘
     │              │             │             │
     ▼              ▼             ▼             ▼
┌──────────────────────────────────────────────────────┐
│           Celery Worker Pool                         │
│  • Executes async tasks                             │
│  • Manages task queue                               │
│  • Handles retries and failures                     │
└──────────────────────────────────────────────────────┘
     │              │             │             │
     └──────────────┼─────────────┼─────────────┘
                    ▼
         ┌──────────────────────┐
         │   PostgreSQL DB      │
         │  (Persistent Store)  │
         └──────────────────────┘
                    │
                    ▼
         ┌──────────────────────┐
         │   Redis Cache        │
         │  (Session/Queue)     │
         └──────────────────────┘
```

## Data Flow Diagram

```
External Source
      │
      ▼
┌─────────────────┐
│ Fetch Content   │
│ (Async HTTP)    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Parse Content   │
│ (Extract data)  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Validate        │
│ (Check quality) │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Check Duplicate │
│ (Hash + Fuzzy)  │
└────────┬────────┘
         │
    ┌────┴────┐
    │          │
   YES        NO
    │          │
    ▼          ▼
  Skip    ┌─────────────┐
          │ Extract     │
          │ Symbols     │
          └────┬────────┘
               │
               ▼
          ┌─────────────┐
          │ Analyze     │
          │ Sentiment   │
          └────┬────────┘
               │
               ▼
          ┌─────────────┐
          │ Score       │
          │ Relevance   │
          └────┬────────┘
               │
               ▼
          ┌─────────────┐
          │ Classify    │
          │ Impact      │
          └────┬────────┘
               │
               ▼
          ┌─────────────┐
          │ Store in DB │
          │ (Upsert)    │
          └────┬────────┘
               │
               ▼
          ┌─────────────┐
          │ Update      │
          │ Indexes     │
          └────┬────────┘
               │
               ▼
          ┌─────────────┐
          │ Invalidate  │
          │ Cache       │
          └─────────────┘
```

## Request Flow Diagram

```
Client Request
      │
      ▼
┌──────────────────────┐
│ FastAPI Router       │
│ (Route matching)     │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ Authentication       │
│ (If required)        │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ Rate Limiting        │
│ (Check quota)        │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ Input Validation     │
│ (Pydantic)           │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ Business Logic       │
│ (Query/Process)      │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ Database Query       │
│ (SQLAlchemy)         │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ Format Response      │
│ (JSON)               │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ Log Request          │
│ (Structured)         │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐
│ Record Metrics       │
│ (Prometheus)         │
└──────────┬───────────┘
           │
           ▼
      Response
```

## Deployment Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                         Load Balancer                                │
│                      (Nginx/AWS ALB)                                 │
└────────────┬──────────────────────────────────────────────────────────┘
             │
    ┌────────┴────────┬────────────┬────────────┐
    │                 │            │            │
    ▼                 ▼            ▼            ▼
┌─────────┐    ┌──────────┐  ┌──────────┐  ┌──────────┐
│ API Pod │    │ API Pod  │  │ API Pod  │  │ API Pod  │
│ (Replica)    │ (Replica)    │ (Replica)    │ (Replica)
└────┬────┘    └────┬─────┘  └────┬─────┘  └────┬─────┘
     │              │             │             │
     └──────────────┼─────────────┼─────────────┘
                    │
    ┌───────────────┼───────────────┐
    │               │               │
    ▼               ▼               ▼
┌──────────┐  ┌──────────┐  ┌──────────┐
│ Worker 1 │  │ Worker 2 │  │ Worker 3 │
│ (Celery) │  │ (Celery) │  │ (Celery) │
└────┬─────┘  └────┬─────┘  └────┬─────┘
     │             │             │
     └─────────────┼─────────────┘
                   │
    ┌──────────────┼──────────────┐
    │              │              │
    ▼              ▼              ▼
┌──────────┐  ┌──────────┐  ┌──────────┐
│PostgreSQL│  │  Redis   │  │Prometheus│
│  (RDS)   │  │ (Cluster)│  │(Monitoring)
└──────────┘  └──────────┘  └──────────┘
```

## Scaling Strategy

```
┌─────────────────────────────────────────────────────────────────────┐
│                    Horizontal Scaling                                │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  API Layer:                                                          │
│  • Add more API instances behind load balancer                      │
│  • Each instance handles independent requests                       │
│  • Stateless design enables easy scaling                            │
│                                                                      │
│  Worker Layer:                                                       │
│  • Add more Celery workers for task processing                      │
│  • Scale based on queue depth                                       │
│  • Auto-scaling based on CPU/memory metrics                         │
│                                                                      │
│  Database Layer:                                                     │
│  • Use managed PostgreSQL (RDS, Cloud SQL)                          │
│  • Read replicas for query scaling                                  │
│  • Connection pooling across instances                              │
│                                                                      │
│  Cache Layer:                                                        │
│  • Redis Cluster for distributed caching                            │
│  • Automatic failover and replication                               │
│  • Consistent hashing for key distribution                          │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

## Monitoring & Observability Stack

```
┌─────────────────────────────────────────────────────────────────────┐
│                    Monitoring Stack                                   │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  Application Metrics:                                                │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │ • Articles collected/processed/deduplicated                 │  │
│  │ • Collection errors and latency                             │  │
│  │ • Processing duration and throughput                        │  │
│  │ • API response times and error rates                        │  │
│  └──────────────────────────────────────────────────────────────┘  │
│                                                                      │
│  Infrastructure Metrics:                                             │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │ • CPU, Memory, Disk usage                                   │  │
│  │ • Network I/O                                               │  │
│  │ • Database connections and queries                          │  │
│  │ • Redis memory and operations                               │  │
│  └──────────────────────────────────────────────────────────────┘  │
│                                                                      │
│  Logging:                                                            │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │ • Structured JSON logs                                      │  │
│  │ • Log aggregation (ELK, Datadog, etc.)                      │  │
│  │ • Searchable and filterable                                 │  │
│  │ • Audit trail for compliance                                │  │
│  └──────────────────────────────────────────────────────────────┘  │
│                                                                      │
│  Alerting:                                                           │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │ • High error rate (>5%)                                     │  │
│  │ • Service down (>1 minute)                                  │  │
│  │ • High latency (p95 >30s)                                   │  │
│  │ • Database issues                                           │  │
│  │ • Resource exhaustion                                       │  │
│  └──────────────────────────────────────────────────────────────┘  │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

## Disaster Recovery Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                    Disaster Recovery                                  │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  Backup Strategy:                                                    │
│  • Daily database backups (automated)                               │
│  • 30-day retention policy                                          │
│  • Cross-region replication                                         │
│  • Point-in-time recovery capability                                │
│                                                                      │
│  Failover Strategy:                                                  │
│  • Database replication (primary-standby)                           │
│  • Automatic failover on primary failure                            │
│  • Connection string update (DNS/config)                            │
│  • RTO: 1 hour, RPO: 15 minutes                                     │
│                                                                      │
│  Recovery Procedures:                                                │
│  • Documented runbooks                                              │
│  • Regular disaster recovery drills                                 │
│  • Automated recovery scripts                                       │
│  • Communication plan                                               │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

## Security Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                    Security Layers                                    │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  Network Security:                                                   │
│  • Firewall rules (allow only necessary ports)                      │
│  • VPC isolation                                                    │
│  • SSL/TLS encryption in transit                                    │
│  • DDoS protection                                                  │
│                                                                      │
│  Application Security:                                               │
│  • Input validation (Pydantic)                                      │
│  • SQL injection prevention (ORM)                                   │
│  • XSS prevention                                                   │
│  • CSRF protection                                                  │
│  • Rate limiting                                                    │
│                                                                      │
│  Data Security:                                                      │
│  • Encryption at rest (database)                                    │
│  • Encryption in transit (TLS)                                      │
│  • Secure credential management                                     │
│  • Data retention policies                                          │
│                                                                      │
│  Access Control:                                                     │
│  • Authentication (API keys/OAuth)                                  │
│  • Authorization (role-based)                                       │
│  • Audit logging                                                    │
│  • Secrets management                                               │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
```

---

This architecture is designed for:
- **Scalability**: Horizontal scaling at all layers
- **Reliability**: Fault tolerance and recovery
- **Performance**: Async processing and caching
- **Observability**: Comprehensive monitoring
- **Security**: Multiple security layers
- **Maintainability**: Clean separation of concerns
