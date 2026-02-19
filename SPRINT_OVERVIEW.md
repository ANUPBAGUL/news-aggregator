# Sprint Plan Overview - Keep Your Sanity Intact

## The Philosophy

**One sprint = One feature = One week = Stable system**

No multi-tasking. No scope creep. Just focused, incremental improvements.

---

## 4-Week Journey

### Week 1: Foundation (500 Stocks)
**Goal**: Scale to 500 stocks without breaking anything
- Load 500 stocks
- Optimize symbol extraction
- Tune database
- Add monitoring
- **Time**: 5 hours
- **Risk**: Low (no API changes)

### Week 2: Market News
**Goal**: Capture market-wide news
- Add market classification
- Create classifier service
- Add market news API
- **Time**: 5 hours
- **Risk**: Low (new feature, no changes to existing)

### Week 3: Sector News
**Goal**: Capture sector-specific news
- Map stocks to sectors
- Update classifier
- Add sector API
- Update dashboard
- **Time**: 4 hours
- **Risk**: Low (extends existing logic)

### Week 4: Smart Alerts
**Goal**: Detect critical news automatically
- Impact scoring
- Alert detection
- Alert API
- Alert dashboard
- **Time**: 4 hours
- **Risk**: Low (new feature)

---

## Daily Routine

### Morning (15 min)
```
1. Read today's tasks
2. Check system health: curl http://localhost:8000/health
3. Review yesterday's progress
4. Plan today's work
```

### During Day (4-6 hours)
```
1. Code one task
2. Test thoroughly
3. Document changes
4. Commit to git
```

### Evening (10 min)
```
1. Run health check
2. Check error logs
3. Document any issues
4. Prepare for tomorrow
```

---

## What Makes This Work

### ✅ Stability First
- Each sprint is independent
- Can rollback anytime
- No breaking changes
- Existing features untouched

### ✅ Clear Success Criteria
- Know exactly when done
- Measurable outcomes
- Easy to verify
- No ambiguity

### ✅ Realistic Timeline
- 4-5 hours per sprint
- 1 week per sprint
- Doable by one person
- Time for testing

### ✅ Easy Rollback
- Git branches for each sprint
- Database backups before changes
- Clear revert procedures
- Tested recovery process

---

## Risk Management

### Low Risk (What We're Doing)
- Adding new features (market news, sectors, alerts)
- Adding new API endpoints
- Adding new database columns (nullable)
- Optimizing existing code

### Medium Risk (Avoid)
- Changing existing API responses
- Modifying core processing logic
- Removing database columns
- Changing database schema significantly

### High Risk (Never Do)
- Rewriting entire modules
- Changing database structure
- Removing features
- Major refactoring

---

## Tools You'll Need

### Daily
```bash
# Health check
curl http://localhost:8000/health

# View logs
docker-compose logs -f api

# Check metrics
curl http://localhost:8000/metrics

# Database query
psql -U news_user -d news_aggregator -c "SELECT COUNT(*) FROM news_articles;"
```

### Weekly
```bash
# Backup database
pg_dump news_aggregator > backup_week_X.sql

# Check performance
docker stats

# Review errors
docker-compose logs api | grep ERROR | wc -l
```

---

## Success Indicators

### After Sprint 1
- ✅ 500 stocks loaded
- ✅ No errors in logs
- ✅ Response time < 200ms
- ✅ Articles collecting normally

### After Sprint 2
- ✅ Market news appearing
- ✅ Classification working
- ✅ New API endpoint working
- ✅ No performance issues

### After Sprint 3
- ✅ Sector news appearing
- ✅ Dashboard showing sectors
- ✅ All sectors covered
- ✅ System stable

### After Sprint 4
- ✅ Critical alerts detected
- ✅ Dashboard showing alerts
- ✅ Real-time updates working
- ✅ System fully featured

---

## Common Issues & Solutions

### "System is slow"
1. Check database size: `psql -U news_user -d news_aggregator -c "SELECT pg_size_pretty(pg_database_size('news_aggregator'));"`
2. Check memory: `docker stats`
3. Optimize indexes: `python migrate.py`
4. Restart services: `docker-compose restart`

### "Articles not appearing"
1. Check Celery: `celery -A tasks inspect active`
2. Check logs: `docker-compose logs celery_worker`
3. Check database: `psql -U news_user -d news_aggregator -c "SELECT COUNT(*) FROM news_articles;"`
4. Restart worker: `docker-compose restart celery_worker`

### "API returning errors"
1. Check logs: `docker-compose logs api`
2. Check health: `curl http://localhost:8000/health`
3. Restart API: `docker-compose restart api`
4. Check database connection: `psql -U news_user -d news_aggregator -c "SELECT 1;"`

### "Dashboard not updating"
1. Check API: `curl http://localhost:8000/news/trending`
2. Check browser console for errors
3. Refresh page
4. Check if API is running: `docker-compose ps`

---

## Weekly Standup Template

```
WEEK X STANDUP
==============

Completed:
- [ ] Sprint X tasks
- [ ] Testing
- [ ] Documentation

Metrics:
- Articles collected: ___
- Error rate: ___
- Response time: ___
- Database size: ___

Issues:
- [ ] None / List issues

Next Week:
- [ ] Sprint X+1 tasks
- [ ] Any blockers to address
```

---

## Git Workflow

```bash
# Start sprint
git checkout -b sprint-1

# During sprint
git add .
git commit -m "Sprint 1: Task description"

# End of sprint
git push origin sprint-1
git checkout main
git merge sprint-1

# If issues
git revert <commit>
```

---

## Backup Strategy

### Before Each Sprint
```bash
# Backup database
pg_dump news_aggregator > backup_sprint_X.sql

# Backup code
git tag sprint-X-start
```

### If Something Goes Wrong
```bash
# Restore database
psql -U news_user -d news_aggregator < backup_sprint_X.sql

# Restore code
git checkout sprint-X-start
```

---

## Time Breakdown

| Activity | Time | Notes |
|----------|------|-------|
| Planning | 30 min | Read sprint goals |
| Coding | 3-4 hours | Implement tasks |
| Testing | 1-2 hours | Verify everything works |
| Documentation | 30 min | Update docs |
| Review | 30 min | Check for issues |
| **Total** | **5-6 hours** | **Per sprint** |

---

## Sanity Checklist

### Keep Your Sanity By
- ✅ Doing one sprint at a time
- ✅ Taking breaks between sprints
- ✅ Testing thoroughly before moving on
- ✅ Keeping backups
- ✅ Documenting everything
- ✅ Not rushing
- ✅ Having clear success criteria
- ✅ Being able to rollback

### Don't
- ❌ Skip testing
- ❌ Rush between sprints
- ❌ Change multiple things at once
- ❌ Ignore errors
- ❌ Forget to backup
- ❌ Work without breaks
- ❌ Ignore performance issues
- ❌ Skip documentation

---

## Your Sprint Schedule

```
Week 1 (Mon-Fri): Sprint 1 - Foundation
  Mon: Load 500 stocks
  Tue: Optimize & tune
  Wed: Add monitoring
  Thu: Testing
  Fri: Review & prepare

Week 2 (Mon-Fri): Sprint 2 - Market News
  Mon: Database & classifier
  Tue: API & testing
  Wed: Integration
  Thu: Testing
  Fri: Review & prepare

Week 3 (Mon-Fri): Sprint 3 - Sectors
  Mon: Sector mapping
  Tue: Classifier update
  Wed: API & dashboard
  Thu: Testing
  Fri: Review & prepare

Week 4 (Mon-Fri): Sprint 4 - Alerts
  Mon: Scoring & alerts
  Tue: API & dashboard
  Wed: Integration
  Thu: Testing
  Fri: Review & celebrate
```

---

## After 4 Weeks

You'll have:
- ✅ 500 stocks tracked
- ✅ Market-level news captured
- ✅ Sector-level news captured
- ✅ Critical alerts working
- ✅ Stable, well-tested system
- ✅ Complete documentation
- ✅ Easy to maintain

---

## Next Steps

1. **Read SPRINT_PLAN.md** - Detailed sprint breakdown
2. **Read DAILY_CHECKLIST.md** - Daily tasks
3. **Start Sprint 1** - Load 500 stocks
4. **Follow the plan** - One sprint per week
5. **Celebrate** - After 4 weeks, you're done!

---

## Remember

> "The best code is code that works, is tested, and can be maintained."

Focus on:
1. **Stability** - Don't break what works
2. **Testing** - Verify everything
3. **Documentation** - Future you will thank you
4. **Incremental** - One feature at a time
5. **Sanity** - Take breaks, don't rush

**You've got this!** 🚀

---

**Questions?** Check the detailed sprint plan or daily checklist.

**Ready to start?** Begin with Sprint 1 tomorrow morning!
