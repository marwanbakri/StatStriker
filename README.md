# StatStriker — Premier League Analytics Dashboard

A full-stack Flask + JavaScript Premier League analytics platform with:
- AI-powered match prediction engine
- Season-over-season player comparison
- Full player stat profiles
- Live gameweek scorers with auto-refresh

---
## StatStriker — Premier League Predictive Analytics Platform

**[Architecture & Design Decisions](./ARCHITECTURE.md)**

## Project Structure

```
statstriker/
├── app.py                  ← Flask backend, prediction engine, all API routes
├── requirements.txt
├── .env.example            ← Copy to .env and add your key
├── templates/
│   └── index.html          ← Single-page 4-tab dashboard
└── static/
    ├── css/
    │   └── style.css       ← Dark orange theme, all components
    └── js/
        └── main.js         ← All tab logic, search, rendering, auto-refresh
```

---

## Setup

### 1. Get your API key
Sign up at https://rapidapi.com and subscribe to **API-Football** (free tier available).
Copy your `X-RapidAPI-Key`.

### 2. Install dependencies
```bash
cd statstriker
pip install -r requirements.txt
```

### 3. Set your API key
```bash
cp .env.example .env
# Edit .env and set RAPIDAPI_KEY=your_key_here
export RAPIDAPI_KEY=your_key_here
```

### 4. Run
```bash
python app.py
# Open http://localhost:5000
```

### 5. Production (Gunicorn)
```bash
gunicorn -w 4 -b 0.0.0.0:8000 app:app
```

---

## API Routes

| Method | Route | Description |
|--------|-------|-------------|
| GET | `/` | Dashboard HTML |
| GET | `/api/upcoming` | Next 10 PL fixtures + predictions |
| GET | `/api/players/search?name=` | Search players by name |
| GET | `/api/players/<id>/stats?season=` | Full stats for one player |
| GET | `/api/compare?p1=&s1=&p2=&s2=` | Head-to-head comparison |
| GET | `/api/players/list?page=` | Paginated player list |
| GET | `/api/live` | Current gameweek live matches + goals |
| GET | `/api/topscorers` | Current season top 20 scorers |

---

## Prediction Engine — How It Works

The `predict_outcome()` function in `app.py` weights five inputs:

| Component | Weight | Description |
|-----------|--------|-------------|
| Home Advantage | 15% | Structural PL home advantage (encoded as 0.62 score) |
| Home Form | 30% | Last 5 results, recency-weighted (W=1, D=0.5, L=0) |
| Away Form | 20% | Away team's form — high away form hurts home team |
| H2H History | 25% | Last 10 H2H results, recency-weighted |
| Style Clash | 10% | Tactical interaction modifier (−0.08 to +0.08) |

**Style Clash Logic:**
- Possession team vs High-Press → slight disadvantage for possession side
- High-Press vs Possession-based buildup → home disruption bonus
- "Park the Bus" (defensive > 0.60) → away nullifies home attack penalty
- Pace team vs high defensive line → counter-attack bonus
- Two direct/pacey teams → open game amplifies home advantage

The composite score is passed through a logistic function and normalised so home\_win + draw + away\_win = 100%.

---

## Notes

- API-Football free tier: 100 requests/day. The `/api/upcoming` route makes ~4 calls per fixture (form, H2H, injuries × 2). Cache aggressively in production.
- For production, wrap `api_get()` with Redis/Memcached caching (TTL: 30 min for fixtures, 5 min for live).
- `CURRENT_SEASON = 2024` means the 2024/25 season. Update to `2025` when the new season starts.
