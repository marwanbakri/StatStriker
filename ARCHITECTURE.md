## System Architecture

### Why WebSockets + Redis?
- WebSockets for real-time comparison updates (vs polling = 10x more queries)
- Redis for caching query results (TTL 15 min reduces DB load)

### Key Optimization: Query Latency
- Baseline: 250ms average
- Bottleneck identified: 8 slow N+1 queries on player performance table
- Solution: Compound indexes on (player_id, season, match_date)
- Result: 250ms → 90ms (36% improvement)

### Ensemble Model Design
- Tried: Random Forest (52% accuracy)
- Added: Tactical formations API + weather + injury data
- Result: 70% accuracy

### Trade-offs
- Caching TTL at 15 min (vs 5 min) = stale data but 40% fewer queries
- Redis memory vs accuracy: decided consistency > real-time for this use case
