# Quick Reference Card - Print This!

## Sprint Execution (One Page)

### Before Sprint
```bash
git checkout -b sprint-X
pg_dump news_aggregator > backup_sprint_X.sql
git tag sprint-X-start
```

### Daily Morning
```bash
curl http://localhost:8000/health
docker-compose logs -f api
# Read today's tasks from DAILY_CHECKLIST.md
```

### Daily Work
```
1. Code one task
2. Test: curl http://localhost:8000/news/...
3. Check logs: docker-compose logs api
4. Commit: git add . && git commit -m "..."
```

### Daily Evening
```bash
curl http://localhost:8000/metrics | grep errors
docker stats --no-stream
docker-compose logs api | grep ERROR
```

### End of Sprint
```bash
git add .
git commit -m "Sprint X: Complete"
git push origin sprint-X
git checkout main
git merge sprint-X
```

### If Issues
```bash
git revert <commit>
psql -U news_user -d news_aggregator < backup_sprint_X.sql
docker-compose restart
```

---

## 4-Week Timeline

| Week | Sprint | Focus | Hours |
|------|--------|-------|-------|
| 1 | Foundation | 500 stocks | 5 |
| 2 | Market News | Market classification | 5 |
| 3 | Sectors | Sector news | 4 |
| 4 | Alerts | Critical alerts | 4 |

---

## Success Criteria

### Sprint 1 ✅
- 500 stocks loaded
- No errors
- Response < 200ms

### Sprint 2 ✅
- Market news working
- Classification > 90%
- API endpoint works

### Sprint 3 ✅
- Sector news working
- All sectors covered
- Dashboard updated

### Sprint 4 ✅
- Alerts detected
- Alert accuracy > 95%
- Real-time updates

---

## Emergency Commands

```bash
# Health check
curl http://localhost:8000/health

# View logs
docker-compose logs -f api

# Restart services
docker-compose restart

# Check database
psql -U news_user -d news_aggregator -c "SELECT COUNT(*) FROM news_articles;"

# Restore backup
psql -U news_user -d news_aggregator < backup_sprint_X.sql

# Rollback code
git revert <commit>
```

---

## Key Files

| File | Purpose |
|------|---------|
| SPRINT_PLAN.md | Detailed sprint breakdown |
| DAILY_CHECKLIST.md | Daily tasks |
| SPRINT_OVERVIEW.md | Overview & philosophy |
| config.py | Configuration |
| main.py | API endpoints |
| tasks.py | Background jobs |

---

## Contacts & Resources

- **API Docs**: http://localhost:8000/docs
- **Dashboard**: http://localhost:8080
- **Prometheus**: http://localhost:9090
- **Database**: psql -U news_user -d news_aggregator

---

## Remember

✅ One sprint at a time
✅ Test everything
✅ Keep backups
✅ Document changes
✅ Take breaks
✅ Don't rush

---

**Print this card and keep it on your desk!**
