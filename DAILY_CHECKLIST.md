# Daily Sprint Checklist

## Before Starting Each Sprint

### Pre-Sprint Setup (30 min)
- [ ] Read sprint goals
- [ ] Review success criteria
- [ ] Create git branch: `git checkout -b sprint-X`
- [ ] Backup current database: `pg_dump news_aggregator > backup.sql`
- [ ] Note current metrics (articles count, error rate)

---

## SPRINT 1: Daily Checklist

### Day 1: Load 500 Stocks
```bash
# Morning
- [ ] Read Task 1.1 requirements
- [ ] Update config.py with 500 stocks
- [ ] Test: python -c "from config import TRACKED_SYMBOLS; print(len(TRACKED_SYMBOLS))"
- [ ] Verify: Should print 500

# Afternoon
- [ ] Optimize symbol extraction (Task 1.2)
- [ ] Test: curl http://localhost:8000/news/RELIANCE
- [ ] Check: Articles appearing in response

# Evening
- [ ] Database tuning (Task 1.3)
- [ ] Restart services: docker-compose restart
- [ ] Verify: docker-compose ps (all running)
```

### Day 2: Monitoring & Verification
```bash
# Morning
- [ ] Add monitoring (Task 1.4)
- [ ] Restart API: docker-compose restart api
- [ ] Check metrics: curl http://localhost:8000/metrics

# Afternoon
- [ ] Run full test suite
- [ ] Check error logs: docker-compose logs api | grep ERROR
- [ ] Verify database: psql -U news_user -d news_aggregator -c "SELECT COUNT(*) FROM news_articles;"

# Evening
- [ ] Document any issues
- [ ] Prepare for Sprint 2
- [ ] Commit changes: git add . && git commit -m "Sprint 1: 500 stocks loaded"
```

---

## SPRINT 2: Daily Checklist

### Day 1: Database & Classifier
```bash
# Morning
- [ ] Create database migration (Task 2.1)
- [ ] Run migration: python migrate.py
- [ ] Verify: psql -U news_user -d news_aggregator -c "\d news_articles"

# Afternoon
- [ ] Create market classifier (Task 2.2)
- [ ] Test classifier: python -c "from services.market_classifier import MarketNewsClassifier; c = MarketNewsClassifier(); print(c.classify('RBI hikes rates', 'Reserve bank...', []))"
- [ ] Verify: Returns market category

# Evening
- [ ] Fix any issues
- [ ] Document classifier behavior
```

### Day 2: API & Testing
```bash
# Morning
- [ ] Update processing pipeline (Task 2.3)
- [ ] Restart Celery: docker-compose restart celery_worker
- [ ] Monitor: docker-compose logs celery_worker | grep "process_articles"

# Afternoon
- [ ] Add market news API (Task 2.4)
- [ ] Test endpoint: curl http://localhost:8000/news/market
- [ ] Verify: Returns market news

# Evening
- [ ] Full system test
- [ ] Check error rate: curl http://localhost:8000/metrics | grep errors
- [ ] Commit: git add . && git commit -m "Sprint 2: Market news classification"
```

---

## SPRINT 3: Daily Checklist

### Day 1: Sectors
```bash
# Morning
- [ ] Add sector mapping (Task 3.1)
- [ ] Verify: python -c "from config import SECTORS; print(len(SECTORS))"
- [ ] Check: All 500 stocks mapped

# Afternoon
- [ ] Update classifier for sectors (Task 3.2)
- [ ] Test: python -c "from services.market_classifier import MarketNewsClassifier; c = MarketNewsClassifier(); print(c.classify('Banking sector news', 'SBIN...', []))"
- [ ] Verify: Returns sector category

# Evening
- [ ] Restart services
- [ ] Monitor logs
```

### Day 2: API & Dashboard
```bash
# Morning
- [ ] Add sector API (Task 3.3)
- [ ] Test: curl http://localhost:8000/news/sector/banking
- [ ] Verify: Returns sector news

# Afternoon
- [ ] Update dashboard (Task 3.4)
- [ ] Test: Open http://localhost:8080
- [ ] Verify: Sector tabs work

# Evening
- [ ] Full system test
- [ ] Commit: git add . && git commit -m "Sprint 3: Sector-level news"
```

---

## SPRINT 4: Daily Checklist

### Day 1: Scoring & Alerts
```bash
# Morning
- [ ] Create impact scorer (Task 4.1)
- [ ] Test: python -c "from services.impact_scorer import ImpactScorer; s = ImpactScorer(); print(s.score({'event_type': 'REGULATORY', 'sentiment': 'negative'}))"
- [ ] Verify: Returns score between 0-1

# Afternoon
- [ ] Create alert system (Task 4.2)
- [ ] Test: python -c "from services.alert_system import AlertSystem; a = AlertSystem(); print(a.should_alert({'title': 'Market crash', 'content': 'circuit breaker', 'impact_level': 'high', 'sentiment': 'negative'}))"
- [ ] Verify: Returns True for critical news

# Evening
- [ ] Restart services
- [ ] Monitor
```

### Day 2: API & Dashboard
```bash
# Morning
- [ ] Add alert API (Task 4.3)
- [ ] Test: curl http://localhost:8000/news/alerts/critical
- [ ] Verify: Returns critical alerts

# Afternoon
- [ ] Update dashboard (Task 4.4)
- [ ] Test: Open http://localhost:8080
- [ ] Verify: Alerts display

# Evening
- [ ] Full system test
- [ ] Performance check
- [ ] Commit: git add . && git commit -m "Sprint 4: Critical alerts"
```

---

## Daily Standup Template

### Every Morning (5 min)
```
What did I do yesterday?
- [ ] Task completed
- [ ] Issues encountered

What will I do today?
- [ ] Task 1
- [ ] Task 2

Blockers?
- [ ] None / List issues
```

---

## Daily Health Check

### Every Evening (10 min)
```bash
# Check system health
curl http://localhost:8000/health

# Check error rate
curl http://localhost:8000/metrics | grep errors_total

# Check database
psql -U news_user -d news_aggregator -c "SELECT COUNT(*) FROM news_articles;"

# Check memory
docker stats --no-stream

# Check logs
docker-compose logs --tail=50 api | grep ERROR
```

---

## Weekly Review

### Every Friday (30 min)
```bash
# Performance metrics
- [ ] Articles collected: ___
- [ ] Error rate: ___
- [ ] Average response time: ___
- [ ] Database size: ___

# Issues encountered
- [ ] List any issues
- [ ] Document solutions

# Next week plan
- [ ] Next sprint tasks
- [ ] Any blockers to address
```

---

## Emergency Procedures

### If System Goes Down
```bash
# 1. Check status
docker-compose ps

# 2. Check logs
docker-compose logs api

# 3. Restart services
docker-compose restart

# 4. Verify health
curl http://localhost:8000/health

# 5. If still down, rollback
git revert <commit>
docker-compose restart
```

### If Database Corrupts
```bash
# 1. Restore from backup
psql -U news_user -d news_aggregator < backup.sql

# 2. Verify
psql -U news_user -d news_aggregator -c "SELECT COUNT(*) FROM news_articles;"

# 3. Restart services
docker-compose restart
```

### If Performance Degrades
```bash
# 1. Check slow queries
psql -U news_user -d news_aggregator -c "SELECT * FROM pg_stat_statements ORDER BY mean_time DESC LIMIT 10;"

# 2. Check memory
docker stats

# 3. Optimize indexes
python migrate.py

# 4. Restart services
docker-compose restart
```

---

## Success Criteria Checklist

### Sprint 1 Complete When
- [ ] 500 stocks loaded
- [ ] No errors in logs
- [ ] Response time < 200ms
- [ ] Error rate < 1%
- [ ] All tests pass

### Sprint 2 Complete When
- [ ] Market news classified
- [ ] API endpoint works
- [ ] Classification accuracy > 90%
- [ ] No performance degradation
- [ ] All tests pass

### Sprint 3 Complete When
- [ ] Sector news working
- [ ] All sectors covered
- [ ] Dashboard updated
- [ ] No performance issues
- [ ] All tests pass

### Sprint 4 Complete When
- [ ] Critical alerts detected
- [ ] Alert accuracy > 95%
- [ ] Dashboard shows alerts
- [ ] Real-time updates working
- [ ] All tests pass

---

## Notes

- Keep this checklist visible during sprint
- Check off items as completed
- Document any deviations
- Update daily
- Review weekly

**Good luck with your sprints!** 🚀
