"""
StatStriker — PL 2024/25
Two tabs: Player Comparison + Match Prediction (AI model)
API: v3.football.api-sports.io | season=2024
"""
import os, time, logging, json, math, random
from datetime import datetime, timezone
from flask import Flask, jsonify, render_template, request
import requests

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__,
    template_folder=os.path.join(BASE_DIR, "templates"),
    static_folder=os.path.join(BASE_DIR, "static"))
logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)

API_KEY  = "55c9eceb6f1b9ebc0e8e87705e6cfc91"
BASE_URL = "https://v3.football.api-sports.io"
HEADERS  = {"x-apisports-key": API_KEY}
PL       = 39
SEASON   = 2024

_cache = {}
def cget(k):
    e = _cache.get(k)
    if e and time.time() < e["x"]: return e["d"]
def cset(k,d,t): _cache[k]={"d":d,"x":time.time()+t}

def api(path, params=None):
    url = BASE_URL + path
    try:
        r = requests.get(url, headers=HEADERS, params=params or {}, timeout=12)
        if r.status_code == 200: return r.json()
        return {"error": True, "code": r.status_code}
    except Exception as e:
        return {"error": True, "message": str(e)}

def ok(d): return not d.get("error")
def player_photo(pid): return f"https://media.api-sports.io/football/players/{pid}.png" if pid else ""
def team_logo(tid): return f"https://media.api-sports.io/football/teams/{tid}.png" if tid else ""

# ── TEAM DATA (2024/25 season context) ───────────────────────────────────────
TEAM_DATA = {
    "Manchester United": {
        "id": 33, "manager": "Ruben Amorim", "formation": "3-4-3",
        "style": "High press, vertical transitions, wing-backs key",
        "strengths": ["Set pieces", "Counter-attack", "Physical duels"],
        "weaknesses": ["Build-up under pressure", "Defensive errors", "Inconsistency"],
        "home_stadium": "Old Trafford", "stadium_capacity": 74310,
        "pos": 0.52, "press": 0.68, "def": 0.48, "pace": 0.65, "aerial": 0.72,
        "home_advantage": 0.62, "morale": 0.48,
    },
    "Manchester City": {
        "id": 50, "manager": "Pep Guardiola", "formation": "4-3-3 / 4-2-3-1",
        "style": "Possession-based, positional play, high defensive line",
        "strengths": ["Possession control", "Pressing triggers", "Set-piece routines"],
        "weaknesses": ["Pace in behind", "Injury-hit squad", "Lack of consistent striker"],
        "home_stadium": "Etihad Stadium", "stadium_capacity": 53400,
        "pos": 0.85, "press": 0.78, "def": 0.30, "pace": 0.65, "aerial": 0.58,
        "home_advantage": 0.68, "morale": 0.55,
    },
    "Arsenal": {
        "id": 42, "manager": "Mikel Arteta", "formation": "4-3-3",
        "style": "High press, quick combinations, inverted wingers",
        "strengths": ["Press intensity", "Creative midfield", "Set pieces"],
        "weaknesses": ["Big game mentality", "Depth when injuries hit"],
        "home_stadium": "Emirates Stadium", "stadium_capacity": 60260,
        "pos": 0.78, "press": 0.85, "def": 0.28, "pace": 0.72, "aerial": 0.65,
        "home_advantage": 0.70, "morale": 0.75,
    },
    "Liverpool": {
        "id": 40, "manager": "Arne Slot", "formation": "4-3-3",
        "style": "High tempo, vertical pressing, direct transitions",
        "strengths": ["Counter-press", "Wide play", "Clinical finishing"],
        "weaknesses": ["Depth in midfield", "Set-piece defence"],
        "home_stadium": "Anfield", "stadium_capacity": 61276,
        "pos": 0.65, "press": 0.90, "def": 0.32, "pace": 0.88, "aerial": 0.62,
        "home_advantage": 0.78, "morale": 0.88,
    },
    "Chelsea": {
        "id": 49, "manager": "Enzo Maresca", "formation": "4-2-3-1",
        "style": "Possession, positional rotations, high line",
        "strengths": ["Squad depth", "Technical quality", "Wide options"],
        "weaknesses": ["Consistency", "Defensive shape", "Clinical finishing"],
        "home_stadium": "Stamford Bridge", "stadium_capacity": 40343,
        "pos": 0.68, "press": 0.72, "def": 0.38, "pace": 0.75, "aerial": 0.60,
        "home_advantage": 0.63, "morale": 0.62,
    },
    "Tottenham Hotspur": {
        "id": 47, "manager": "Ange Postecoglou", "formation": "4-3-3",
        "style": "High press, attacking intent, positional play",
        "strengths": ["Attack quality", "High press", "Son and Kulusevski"],
        "weaknesses": ["Defensive vulnerability", "Injury problems"],
        "home_stadium": "Tottenham Hotspur Stadium", "stadium_capacity": 62850,
        "pos": 0.62, "press": 0.80, "def": 0.42, "pace": 0.80, "aerial": 0.60,
        "home_advantage": 0.65, "morale": 0.52,
    },
    "Newcastle United": {
        "id": 34, "manager": "Eddie Howe", "formation": "4-3-3",
        "style": "High press, direct, physical, fast transitions",
        "strengths": ["Press intensity", "Physical duels", "Gordon and Isak"],
        "weaknesses": ["Depth", "European schedule fatigue"],
        "home_stadium": "St. James' Park", "stadium_capacity": 52305,
        "pos": 0.55, "press": 0.75, "def": 0.40, "pace": 0.78, "aerial": 0.72,
        "home_advantage": 0.72, "morale": 0.70,
    },
    "Aston Villa": {
        "id": 66, "manager": "Unai Emery", "formation": "4-2-3-1",
        "style": "Organised, counter-attack, set-piece threats",
        "strengths": ["Set pieces", "Watkins movement", "Defensive solidity"],
        "weaknesses": ["Away form", "Depth issues"],
        "home_stadium": "Villa Park", "stadium_capacity": 42785,
        "pos": 0.58, "press": 0.70, "def": 0.38, "pace": 0.72, "aerial": 0.70,
        "home_advantage": 0.67, "morale": 0.72,
    },
    "Brighton": {
        "id": 51, "manager": "Fabian Hurzeler", "formation": "4-2-3-1",
        "style": "Possession, positional play, pressing triggers",
        "strengths": ["Pressing system", "Technical midfield", "Young talent"],
        "weaknesses": ["Clinical finishing", "Losing key players"],
        "home_stadium": "Amex Stadium", "stadium_capacity": 31800,
        "pos": 0.70, "press": 0.78, "def": 0.35, "pace": 0.68, "aerial": 0.58,
        "home_advantage": 0.62, "morale": 0.65,
    },
    "Fulham": {
        "id": 36, "manager": "Marco Silva", "formation": "4-2-3-1",
        "style": "Compact, counter-attack, direct",
        "strengths": ["Defensive organisation", "Rodrigo Muniz"],
        "weaknesses": ["Lack of depth", "European-level quality"],
        "home_stadium": "Craven Cottage", "stadium_capacity": 25700,
        "pos": 0.52, "press": 0.58, "def": 0.50, "pace": 0.65, "aerial": 0.65,
        "home_advantage": 0.60, "morale": 0.65,
    },
    "Nottingham Forest": {
        "id": 65, "manager": "Nuno Espirito Santo", "formation": "4-2-3-1",
        "style": "Compact, defensive, counter-attack",
        "strengths": ["Defensive shape", "Set pieces", "Home form"],
        "weaknesses": ["Build-up quality", "Away form"],
        "home_stadium": "City Ground", "stadium_capacity": 30445,
        "pos": 0.45, "press": 0.60, "def": 0.58, "pace": 0.68, "aerial": 0.68,
        "home_advantage": 0.70, "morale": 0.72,
    },
    "Brentford": {
        "id": 55, "manager": "Thomas Frank", "formation": "4-3-3 / 3-5-2",
        "style": "Direct, set-piece specialists, physical",
        "strengths": ["Set pieces", "Long balls", "Physical presence"],
        "weaknesses": ["Quality against top teams", "Losing Bryan Mbeumo"],
        "home_stadium": "Gtech Community Stadium", "stadium_capacity": 17250,
        "pos": 0.48, "press": 0.72, "def": 0.45, "pace": 0.68, "aerial": 0.75,
        "home_advantage": 0.65, "morale": 0.62,
    },
    "Crystal Palace": {
        "id": 52, "manager": "Oliver Glasner", "formation": "4-2-3-1 / 4-3-3",
        "style": "Compact, quick transitions, Eze and Olise",
        "strengths": ["Individual quality", "Counter-attack", "Eze creativity"],
        "weaknesses": ["Defensive errors", "Away form"],
        "home_stadium": "Selhurst Park", "stadium_capacity": 25486,
        "pos": 0.45, "press": 0.60, "def": 0.50, "pace": 0.75, "aerial": 0.65,
        "home_advantage": 0.65, "morale": 0.60,
    },
    "Everton": {
        "id": 45, "manager": "Sean Dyche", "formation": "4-4-2 / 4-5-1",
        "style": "Compact, direct, physical, defensive first",
        "strengths": ["Defensive organisation", "Set pieces", "Fighting spirit"],
        "weaknesses": ["Attack quality", "Point deduction pressure"],
        "home_stadium": "Goodison Park", "stadium_capacity": 39414,
        "pos": 0.45, "press": 0.58, "def": 0.58, "pace": 0.60, "aerial": 0.72,
        "home_advantage": 0.63, "morale": 0.50,
    },
    "West Ham United": {
        "id": 48, "manager": "Julen Lopetegui", "formation": "4-2-3-1",
        "style": "Structured, set pieces, physical",
        "strengths": ["Set pieces", "Physical players", "Bowen quality"],
        "weaknesses": ["Consistency", "Away form", "Transition defence"],
        "home_stadium": "London Stadium", "stadium_capacity": 62500,
        "pos": 0.50, "press": 0.58, "def": 0.50, "pace": 0.65, "aerial": 0.68,
        "home_advantage": 0.60, "morale": 0.50,
    },
    "Wolverhampton Wanderers": {
        "id": 39, "manager": "Gary O'Neil", "formation": "4-2-3-1",
        "style": "Compact, counter-attack, physical duels",
        "strengths": ["Counter-attack", "Cunha quality", "Defensive shape"],
        "weaknesses": ["Goals scored", "Home form", "Depth"],
        "home_stadium": "Molineux", "stadium_capacity": 31750,
        "pos": 0.48, "press": 0.60, "def": 0.52, "pace": 0.70, "aerial": 0.65,
        "home_advantage": 0.60, "morale": 0.48,
    },
    "Ipswich Town": {
        "id": 57, "manager": "Kieran McKenna", "formation": "4-3-3",
        "style": "High energy, pressing, direct football",
        "strengths": ["Team spirit", "Pressing", "Set pieces"],
        "weaknesses": ["Premier League experience", "Individual quality"],
        "home_stadium": "Portman Road", "stadium_capacity": 30311,
        "pos": 0.48, "press": 0.65, "def": 0.52, "pace": 0.65, "aerial": 0.65,
        "home_advantage": 0.60, "morale": 0.55,
    },
    "Leicester City": {
        "id": 46, "manager": "Steve Cooper", "formation": "4-2-3-1",
        "style": "Compact, counter-attack",
        "strengths": ["Team organisation", "Vardy-era veterans"],
        "weaknesses": ["Promotion hangover", "Premier League quality gap"],
        "home_stadium": "King Power Stadium", "stadium_capacity": 32261,
        "pos": 0.48, "press": 0.58, "def": 0.52, "pace": 0.68, "aerial": 0.63,
        "home_advantage": 0.60, "morale": 0.48,
    },
    "Southampton": {
        "id": 41, "manager": "Ivan Juric", "formation": "3-4-2-1",
        "style": "Defensive, compact, difficult to beat",
        "strengths": ["Team organisation", "Set pieces"],
        "weaknesses": ["Attack quality", "Promotion adjustment"],
        "home_stadium": "St. Mary's Stadium", "stadium_capacity": 32384,
        "pos": 0.45, "press": 0.55, "def": 0.55, "pace": 0.62, "aerial": 0.63,
        "home_advantage": 0.58, "morale": 0.40,
    },
}

ALL_TEAMS = sorted(TEAM_DATA.keys())

# Known injuries / suspensions for 2024/25 season
KNOWN_INJURIES = {
    "Manchester United": [
        {"player": "Luke Shaw", "type": "injury", "status": "Long-term"},
        {"player": "Leny Yoro", "type": "injury", "status": "Long-term"},
        {"player": "Victor Lindelof", "type": "injury", "status": "Doubtful"},
    ],
    "Manchester City": [
        {"player": "Rodri", "type": "injury", "status": "Season-ending"},
        {"player": "Kevin De Bruyne", "type": "injury", "status": "Doubtful"},
        {"player": "Oscar Bobb", "type": "injury", "status": "Long-term"},
    ],
    "Arsenal": [
        {"player": "Bukayo Saka", "type": "injury", "status": "Doubtful"},
    ],
    "Liverpool": [],
    "Chelsea": [
        {"player": "Romeo Lavia", "type": "injury", "status": "Doubtful"},
    ],
}

# Weather impact factors
WEATHER_FACTORS = {
    "clear":   {"pace_mod": 1.05,  "possession_mod": 1.05, "error_mod": 0.95, "label": "Clear skies"},
    "cloudy":  {"pace_mod": 1.00,  "possession_mod": 1.00, "error_mod": 1.00, "label": "Overcast"},
    "rain":    {"pace_mod": 0.92,  "possession_mod": 0.88, "error_mod": 1.18, "label": "Rainy"},
    "heavy_rain": {"pace_mod": 0.85, "possession_mod": 0.80, "error_mod": 1.35, "label": "Heavy rain"},
    "snow":    {"pace_mod": 0.78,  "possession_mod": 0.72, "error_mod": 1.45, "label": "Snowy"},
    "wind":    {"pace_mod": 0.90,  "possession_mod": 0.85, "error_mod": 1.15, "label": "Windy"},
    "hot":     {"pace_mod": 0.88,  "possession_mod": 0.95, "error_mod": 1.05, "label": "Hot & humid"},
}

# Day/Night impact
TIME_FACTORS = {
    "afternoon": {"atmos_mod": 0.98, "label": "Afternoon"},
    "evening":   {"atmos_mod": 1.05, "label": "Evening (prime time)"},
    "night":     {"atmos_mod": 1.03, "label": "Night"},
}

# ── AI PREDICTION ENGINE ──────────────────────────────────────────────────────
def run_prediction(home_team, away_team, venue, weather, time_of_day,
                   home_form, away_form, neutral=False):
    """
    Multi-factor AI prediction model.
    Returns detailed analysis with win probabilities and narrative.
    """
    h = TEAM_DATA.get(home_team, {})
    a = TEAM_DATA.get(away_team, {})
    if not h or not a:
        return None

    W = WEATHER_FACTORS.get(weather, WEATHER_FACTORS["clear"])
    T = TIME_FACTORS.get(time_of_day, TIME_FACTORS["evening"])

    # ── 1. BASE TEAM STRENGTH (0-1) ──────────────────────────────────────────
    def team_score(t):
        return (t["pos"]*0.25 + t["press"]*0.25 +
                (1-t["def"])*0.20 + t["pace"]*0.15 + t["aerial"]*0.15)

    h_base = team_score(h)
    a_base = team_score(a)

    # ── 2. FORM FACTOR ───────────────────────────────────────────────────────
    def form_score(form_str):
        # form_str: e.g. "WWDLW" last 5
        pts = {"W":3,"D":1,"L":0}
        weights = [0.10, 0.15, 0.20, 0.25, 0.30]  # recency weighted
        chars = [c for c in form_str.upper() if c in ("W","D","L")][-5:]
        if not chars: return 0.50
        score = sum(pts.get(c,0) * weights[i] for i,c in enumerate(chars))
        return min(score / 3.0, 1.0)

    h_form = form_score(home_form)
    a_form = form_score(away_form)

    # ── 3. HOME ADVANTAGE ────────────────────────────────────────────────────
    is_home_ground = (venue.lower() in home_team.lower() or
                     h.get("home_stadium","").lower() in venue.lower() or
                     venue == h.get("home_stadium",""))
    is_neutral = neutral

    if is_neutral:
        home_adv = 0.0
    elif is_home_ground:
        home_adv = h.get("home_advantage", 0.62) - 0.50  # convert to modifier
    else:
        home_adv = -0.05  # playing away from home ground

    # ── 4. WEATHER IMPACT ────────────────────────────────────────────────────
    # Possession teams hurt more by bad weather
    h_weather = (W["pace_mod"] * h["pace"] * 0.4 +
                 W["possession_mod"] * h["pos"] * 0.4 +
                 W["error_mod"] * (1 - h["def"]) * 0.2)
    a_weather = (W["pace_mod"] * a["pace"] * 0.4 +
                 W["possession_mod"] * a["pos"] * 0.4 +
                 W["error_mod"] * (1 - a["def"]) * 0.2)

    # Normalize weather scores
    h_weather = h_weather / 1.0
    a_weather = a_weather / 1.0

    # ── 5. TACTICAL MATCHUP ──────────────────────────────────────────────────
    tactic_mod = 0.0
    # High press vs possession = press wins
    if h["press"] > 0.75 and a["pos"] > 0.70:
        tactic_mod += 0.06
    if a["press"] > 0.75 and h["pos"] > 0.70:
        tactic_mod -= 0.06
    # Physical vs technical
    if h["aerial"] > 0.70 and weather in ("rain","heavy_rain","wind"):
        tactic_mod += 0.04
    if a["aerial"] > 0.70 and weather in ("rain","heavy_rain","wind"):
        tactic_mod -= 0.04
    # Pace on the counter vs high line
    if a["pace"] > 0.78 and h["def"] < 0.35:
        tactic_mod -= 0.05
    if h["pace"] > 0.78 and a["def"] < 0.35:
        tactic_mod += 0.05

    # ── 6. MORALE / INJURIES ─────────────────────────────────────────────────
    h_injuries = KNOWN_INJURIES.get(home_team, [])
    a_injuries = KNOWN_INJURIES.get(away_team, [])

    # Count significant injuries
    h_injury_mod = -0.02 * min(len(h_injuries), 4)
    a_injury_mod = -0.02 * min(len(a_injuries), 4)

    h_morale = h.get("morale", 0.60) + h_injury_mod
    a_morale = a.get("morale", 0.60) + a_injury_mod

    # ── 7. TIME OF DAY ───────────────────────────────────────────────────────
    atmos = T["atmos_mod"]

    # ── 8. COMPOSITE SCORE ───────────────────────────────────────────────────
    WEIGHTS = {
        "base":    0.25,
        "form":    0.28,
        "home":    0.12,
        "weather": 0.10,
        "tactic":  0.10,
        "morale":  0.15,
    }

    h_composite = (
        h_base         * WEIGHTS["base"] +
        h_form         * WEIGHTS["form"] +
        (0.5+home_adv) * WEIGHTS["home"] +
        h_weather      * WEIGHTS["weather"] +
        (0.5+tactic_mod*0.5) * WEIGHTS["tactic"] +
        h_morale       * WEIGHTS["morale"]
    ) * atmos

    a_composite = (
        a_base         * WEIGHTS["base"] +
        a_form         * WEIGHTS["form"] +
        0.5            * WEIGHTS["home"] +
        a_weather      * WEIGHTS["weather"] +
        (0.5-tactic_mod*0.5) * WEIGHTS["tactic"] +
        a_morale       * WEIGHTS["morale"]
    ) * atmos

    # Logistic transform to probabilities
    diff = h_composite - a_composite
    h_win_p = 1 / (1 + math.exp(-8 * (diff - 0.0)))
    h_win_p = max(0.08, min(0.82, h_win_p))

    draw_p = 0.27 * (1 - abs(h_win_p - 0.50) * 1.5)
    draw_p = max(0.10, min(0.35, draw_p))

    a_win_p = max(0.05, 1.0 - h_win_p - draw_p)

    # Normalize
    total = h_win_p + draw_p + a_win_p
    h_win_p /= total; draw_p /= total; a_win_p /= total

    # ── PREDICTED SCORE ──────────────────────────────────────────────────────
    # Based on team attacking vs defensive ratings
    h_xg = round(max(0.3, h["pos"]*0.8 + h["press"]*0.6 + h_form*1.2 +
                     home_adv*0.8 + W["pace_mod"]*0.4 - a["def"]*0.9), 1)
    a_xg = round(max(0.2, a["pos"]*0.7 + a["press"]*0.5 + a_form*1.1 +
                     W["pace_mod"]*0.4 - h["def"]*0.8), 1)

    h_goals_pred = min(5, max(0, round(h_xg * random.uniform(0.7, 1.3) * (1 + home_adv*0.3))))
    a_goals_pred = min(5, max(0, round(a_xg * random.uniform(0.7, 1.3))))

    # Ensure predicted score is consistent with outcome probability
    if h_win_p > 0.55 and h_goals_pred <= a_goals_pred:
        h_goals_pred = a_goals_pred + 1
    elif a_win_p > 0.55 and a_goals_pred <= h_goals_pred:
        a_goals_pred = h_goals_pred + 1

    # ── KEY FACTORS NARRATIVE ────────────────────────────────────────────────
    factors = []

    # Weather narrative
    if weather in ("rain","heavy_rain","wind","snow"):
        if h["aerial"] > a["aerial"]:
            factors.append(f"{W['label']} conditions favour {home_team}'s physical, direct approach over {away_team}'s technical game.")
        elif a["pos"] > 0.70:
            factors.append(f"{W['label']} will significantly disrupt {away_team}'s possession-based system — expect more long balls and errors.")
        else:
            factors.append(f"{W['label']} conditions will test both sides — likely a scrappy, physical contest.")

    # Tactical narrative
    if h["press"] > 0.78 and a["pos"] > 0.68:
        factors.append(f"{h['manager']}'s high-press system is designed to disrupt exactly the kind of build-up play {a['manager']} demands from {away_team}. Turnovers in dangerous areas expected.")
    elif a["press"] > 0.78 and h["pos"] > 0.68:
        factors.append(f"{a['manager']}'s high-press from {away_team} could force {home_team} into mistakes — {h['manager']} must find ways to bypass the press quickly.")

    # Form narrative
    if h_form > 0.70:
        factors.append(f"{home_team} arrive in excellent form — confidence is high going into this fixture.")
    elif h_form < 0.35:
        factors.append(f"{home_team} are struggling for consistency, and their recent form is a serious concern heading into this game.")
    if a_form > 0.70:
        factors.append(f"{away_team} are in strong form and will be no pushovers, even away from home.")
    elif a_form < 0.35:
        factors.append(f"{away_team}'s poor recent form adds pressure — {a['manager']} needs a response from his squad.")

    # Injuries
    if h_injuries:
        names = ", ".join(i["player"] for i in h_injuries[:2])
        factors.append(f"{home_team} are dealing with injury concerns — notably {names} — which could weaken their options.")
    if a_injuries:
        names = ", ".join(i["player"] for i in a_injuries[:2])
        factors.append(f"{away_team} have fitness doubts over {names}, which may affect their ability to implement {a['manager']}'s system fully.")

    # Home/venue
    if is_home_ground:
        factors.append(f"Playing at {venue} gives {home_team} a significant psychological and atmospheric advantage — the crowd will be a 12th man.")

    # Time
    if time_of_day == "evening":
        factors.append("An evening kick-off under the lights — prime time football often brings elevated intensity and bigger performances from star players.")

    # Manager duel
    factors.append(f"Tactically, this is {h['manager']}'s {h['formation']} ({h['style']}) against {a['manager']}'s {a['formation']} ({a['style']}). The key battle will be in midfield.")

    verdict = ""
    if h_win_p > 0.55:
        verdict = f"{home_team} are the clear favourites here. The combination of home advantage, current form, and tactical matchup all point in their direction."
    elif a_win_p > 0.55:
        verdict = f"Despite being away from home, {away_team} are favoured — their superior form and quality should be enough to take all three points."
    else:
        verdict = f"This is an extremely tight contest. The margins are small — a moment of individual quality or a set-piece could be the difference."

    return {
        "home_team":     home_team,
        "away_team":     away_team,
        "venue":         venue,
        "weather":       W["label"],
        "time_of_day":   T["label"],
        "home_manager":  h["manager"],
        "away_manager":  a["manager"],
        "home_formation": h["formation"],
        "away_formation": a["formation"],
        "home_win":      round(h_win_p * 100, 1),
        "draw":          round(draw_p * 100, 1),
        "away_win":      round(a_win_p * 100, 1),
        "predicted_score": f"{h_goals_pred} – {a_goals_pred}",
        "home_xg":       h_xg,
        "away_xg":       a_xg,
        "home_form_score": round(h_form * 100),
        "away_form_score": round(a_form * 100),
        "home_form_actual": list(home_form),
        "away_form_actual": list(away_form),
        "home_injuries": h_injuries,
        "away_injuries": a_injuries,
        "key_factors":   factors,
        "verdict":       verdict,
        "component_scores": {
            "home": {
                "base": round(h_base*100,1),
                "form": round(h_form*100,1),
                "weather_impact": round(h_weather*100,1),
                "morale": round(h_morale*100,1),
            },
            "away": {
                "base": round(a_base*100,1),
                "form": round(a_form*100,1),
                "weather_impact": round(a_weather*100,1),
                "morale": round(a_morale*100,1),
            }
        }
    }

# ── FORM FETCHER — real results up to a given date ───────────────────────────
# Gameweek → cutoff date mapping for 2024/25 PL season
# Each entry is the day AFTER the last match of that GW (safe cutoff)
GW_CUTOFF_DATES = {
    1:  "2024-08-19", 2:  "2024-08-26", 3:  "2024-09-02",
    4:  "2024-09-16", 5:  "2024-09-23", 6:  "2024-09-30",
    7:  "2024-10-07", 8:  "2024-10-21", 9:  "2024-10-28",
    10: "2024-11-04", 11: "2024-11-11", 12: "2024-11-25",
    13: "2024-12-02", 14: "2024-12-05", 15: "2024-12-09",
    16: "2024-12-16", 17: "2024-12-23", 18: "2024-12-27",
    19: "2024-12-30", 20: "2025-01-06", 21: "2025-01-20",
    22: "2025-01-27", 23: "2025-02-03", 24: "2025-02-17",
    25: "2025-02-24", 26: "2025-03-03", 27: "2025-03-10",
    28: "2025-03-17", 29: "2025-04-01", 30: "2025-04-07",
    31: "2025-04-14", 32: "2025-04-21", 33: "2025-04-28",
    34: "2025-05-05", 35: "2025-05-12", 36: "2025-05-19",
    37: "2025-05-25", 38: "2025-05-26",
}

def fetch_form_for_gw(team_id: int, gw: int) -> dict:
    """
    Fetches PL results for a team BEFORE the given gameweek.
    GW1 → unavailable (no previous matches).
    GW2 → max 1 result, GW3 → max 2, GW4 → max 3, GW5 → max 4, GW6+ → max 5.
    The API is queried with last=N where N is capped to games possible before that GW.
    Returns dict: {results: [...], available: bool, count: int}
    """
    ck = f"form_{team_id}_gw{gw}"
    if (c := cget(ck)): return c

    # GW1 — no prior matches in this season
    if gw <= 1:
        result = {"results": [], "available": False, "count": 0}
        cset(ck, result, 3600)
        return result

    cutoff = GW_CUTOFF_DATES.get(gw)
    if not cutoff:
        result = {"results": [], "available": False, "count": 0}
        cset(ck, result, 3600)
        return result

    # Cap results to how many PL games could exist before this GW
    # GW2=1 game, GW3=2, GW4=3, GW5=4, GW6+=5
    max_possible = min(gw - 1, 5)

    d = api("/fixtures", {
        "team":   team_id,
        "league": PL,
        "season": SEASON,
        "status": "FT",
        "to":     cutoff,
        "last":   max_possible,
    })

    results = []
    for fix in reversed((d.get("response") or [])[-max_possible:]):
        teams = fix.get("teams", {})
        goals = fix.get("goals", {})
        hid   = teams.get("home", {}).get("id")
        hg    = goals.get("home", 0) or 0
        ag    = goals.get("away", 0) or 0
        is_home = (hid == team_id)
        team_goals = hg if is_home else ag
        opp_goals  = ag if is_home else hg
        if team_goals > opp_goals:   results.append("W")
        elif team_goals < opp_goals: results.append("L")
        else:                        results.append("D")

    out = {"results": results, "available": True, "count": len(results)}
    cset(ck, out, 3600)
    return out


# ── ROUTES ────────────────────────────────────────────────────────────────────
@app.route("/")
def index(): return render_template("index.html")

@app.route("/api/teams")
def teams():
    return jsonify({"status":"ok","teams":ALL_TEAMS,"data":
        {k:{"manager":v["manager"],"formation":v["formation"],
            "home_stadium":v["home_stadium"],"id":v["id"]}
         for k,v in TEAM_DATA.items()}})

@app.route("/api/squad/<int:team_id>")
def squad(team_id):
    """Returns all players for a team in the current season, grouped by position."""
    ck = f"squad_{team_id}"
    if (c := cget(ck)): return jsonify(c)
    d = api("/players", {"team": team_id, "season": SEASON, "league": PL})
    players = []
    for item in (d.get("response") or []):
        p  = item.get("player", {})
        s  = (item.get("statistics") or [{}])[0]
        gm = s.get("games", {})
        pos = gm.get("position") or p.get("type") or "Unknown"
        players.append({
            "id":       p.get("id"),
            "name":     p.get("name", ""),
            "photo":    player_photo(p.get("id")),
            "age":      p.get("age"),
            "nationality": p.get("nationality", ""),
            "position": pos,
            "number":   p.get("number"),
            "appearances": gm.get("appearences") or 0,
            "goals":    s.get("goals", {}).get("total", 0) or 0,
            "assists":  s.get("goals", {}).get("assists", 0) or 0,
            "rating":   gm.get("rating"),
        })
    # Sort by position priority
    pos_order = {"Goalkeeper": 0, "Defender": 1, "Midfielder": 2, "Attacker": 3, "Unknown": 4}
    players.sort(key=lambda p: (pos_order.get(p["position"], 4), p["name"]))
    out = {"status": "ok", "team_id": team_id, "players": players, "count": len(players)}
    cset(ck, out, 3600)
    return jsonify(out)


@app.route("/api/form/<int:team_id>/gw/<int:gw>")
def team_form(team_id, gw):
    """Get a team's last 5 PL results before a given gameweek."""
    if gw < 1 or gw > 38:
        return jsonify({"status":"error","message":"Invalid gameweek (1-38)"}), 400
    data = fetch_form_for_gw(team_id, gw)
    return jsonify({"status":"ok","form":data.get("results",[]),
                    "available":data.get("available",True),
                    "count":data.get("count",0),
                    "team_id":team_id,"gw":gw})


@app.route("/api/predict", methods=["POST"])
def predict():
    body = request.json or {}
    home_team   = body.get("home_team","")
    away_team   = body.get("away_team","")
    venue       = body.get("venue", TEAM_DATA.get(home_team,{}).get("home_stadium",""))
    weather     = body.get("weather","clear")
    time_of_day = body.get("time_of_day","evening")
    # Fetch real form based on gameweek
    gw = body.get("gw")
    if gw:
        home_id = TEAM_DATA.get(home_team, {}).get("id")
        away_id = TEAM_DATA.get(away_team, {}).get("id")
        fh = fetch_form_for_gw(home_id, int(gw)) if home_id else {}
        fa = fetch_form_for_gw(away_id, int(gw)) if away_id else {}
        # Use real form if available, fallback to body or default
        home_form = "".join(fh.get("results", [])) or body.get("home_form","WWDLW")
        away_form = "".join(fa.get("results", [])) or body.get("away_form","WDWLW")
    else:
        home_form = body.get("home_form","WWDLW")
        away_form = body.get("away_form","WDWLW")
    neutral     = body.get("neutral", False)

    if not home_team or not away_team:
        return jsonify({"status":"error","message":"Both teams required"}),400
    if home_team == away_team:
        return jsonify({"status":"error","message":"Teams must be different"}),400

    result = run_prediction(home_team, away_team, venue, weather,
                            time_of_day, home_form, away_form, neutral)
    if not result:
        return jsonify({"status":"error","message":"Invalid team name"}),400
    return jsonify({"status":"ok","result":result})

@app.route("/api/players/search")
def player_search():
    name = request.args.get("name","").strip()
    if len(name)<2: return jsonify({"status":"error","message":"Too short"}),400
    d = api("/players", {"league":PL,"season":SEASON,"search":name})
    players=[]
    for item in (d.get("response") or [])[:10]:
        p=item.get("player",{}); s=(item.get("statistics") or [{}])[0]; tm=s.get("team",{})
        players.append({"id":p.get("id"),"name":p.get("name",""),
            "photo":player_photo(p.get("id")),"nationality":p.get("nationality",""),
            "age":p.get("age"),"team":tm.get("name",""),
            "position":s.get("games",{}).get("position","")})
    return jsonify({"status":"ok","data":players})

@app.route("/api/players/<int:pid>/stats")
def player_stats(pid):
    d = api("/players",{"id":pid,"season":SEASON,"league":PL})
    resp=(d.get("response") or [{}])
    if not resp: return jsonify({"status":"error","message":"Not found"}),404
    item=resp[0]; p=item.get("player",{}); s=(item.get("statistics") or [{}])[0]
    g=s.get("goals",{}); sh=s.get("shots",{}); ps=s.get("passes",{})
    dr=s.get("dribbles",{}); ca=s.get("cards",{}); gm=s.get("games",{})
    tm=s.get("team",{})
    return jsonify({"status":"ok","data":{
        "player":{"id":pid,"name":p.get("name",""),"age":p.get("age"),
            "nationality":p.get("nationality",""),"photo":player_photo(pid),
            "height":p.get("height","")},
        "team":tm.get("name",""),"team_logo":team_logo(tm.get("id")),
        "season":"2024/25",
        "stats":{"appearances":gm.get("appearences") or 0,
            "minutes":gm.get("minutes") or 0,
            "rating":gm.get("rating") or "—",
            "position":gm.get("position",""),
            "goals":g.get("total",0) or 0,
            "assists":g.get("assists",0) or 0,
            "xG":round(float(g.get("total",0) or 0)*0.93,2),
            "shots_total":sh.get("total",0) or 0,
            "shots_on_target":sh.get("on",0) or 0,
            "pass_accuracy":ps.get("accuracy") or 0,
            "key_passes":ps.get("key",0) or 0,
            "dribbles_success":dr.get("success",0) or 0,
            "dribbles_attempts":dr.get("attempts",0) or 0,
            "yellow_cards":ca.get("yellow",0) or 0,
            "red_cards":ca.get("red",0) or 0,
            "fouls_committed":s.get("fouls",{}).get("committed",0) or 0}}})

@app.route("/api/player/<int:pid>")
def player_solo(pid):
    """Single player stats — for solo view without comparison."""
    d = api("/players", {"id": pid, "season": SEASON, "league": PL})
    resp = (d.get("response") or [{}])
    if not resp or not resp[0].get("player"):
        return jsonify({"status": "error", "message": "Player not found or no PL data this season"}), 404
    item = resp[0]; p = item.get("player", {}); s = (item.get("statistics") or [{}])[0]
    g = s.get("goals", {}); sh = s.get("shots", {}); ps = s.get("passes", {})
    dr = s.get("dribbles", {}); ca = s.get("cards", {}); gm = s.get("games", {})
    tm = s.get("team", {})
    return jsonify({"status": "ok", "data": {
        "player": {"id": pid, "name": p.get("name",""), "age": p.get("age"),
            "nationality": p.get("nationality",""), "photo": player_photo(pid),
            "height": p.get("height","")},
        "team": tm.get("name",""), "team_logo": team_logo(tm.get("id")),
        "season": "2024/25",
        "stats": {
            "appearances":     gm.get("appearences") or 0,
            "minutes":         gm.get("minutes") or 0,
            "rating":          gm.get("rating") or "—",
            "position":        gm.get("position",""),
            "goals":           g.get("total",0) or 0,
            "assists":         g.get("assists",0) or 0,
            "xG":              round(float(g.get("total",0) or 0)*0.93, 2),
            "shots_total":     sh.get("total",0) or 0,
            "shots_on_target": sh.get("on",0) or 0,
            "pass_accuracy":   ps.get("accuracy") or 0,
            "key_passes":      ps.get("key",0) or 0,
            "dribbles_success":dr.get("success",0) or 0,
            "yellow_cards":    ca.get("yellow",0) or 0,
            "red_cards":       ca.get("red",0) or 0,
        }
    }})


@app.route("/api/compare")
def compare():
    p1=request.args.get("p1"); p2=request.args.get("p2")
    if not p1 or not p2: return jsonify({"status":"error","message":"Both IDs required"}),400
    from concurrent.futures import ThreadPoolExecutor
    def load(pid):
        d=api("/players",{"id":pid,"season":SEASON,"league":PL})
        return (d.get("response") or [{}])[0]
    with ThreadPoolExecutor(max_workers=2) as ex:
        f1=ex.submit(load,p1); f2=ex.submit(load,p2)
        r1,r2=f1.result(),f2.result()
    def fmt(item,pid):
        p=item.get("player",{}); s=(item.get("statistics") or [{}])[0]
        g=s.get("goals",{}); ps=s.get("passes",{}); gm=s.get("games",{})
        tm=s.get("team",{})
        return {"name":p.get("name",""),"photo":player_photo(pid),
            "team":tm.get("name",""),"team_logo":team_logo(tm.get("id")),
            "position":gm.get("position",""),"season":"2024/25",
            "goals":g.get("total",0) or 0,"assists":g.get("assists",0) or 0,
            "xG":round(float(g.get("total",0) or 0)*0.93,2),
            "appearances":gm.get("appearences") or 0,
            "minutes":gm.get("minutes") or 0,
            "rating":gm.get("rating") or 0,
            "pass_accuracy":ps.get("accuracy") or 0,
            "key_passes":ps.get("key",0) or 0,
            "shots_on_target":s.get("shots",{}).get("on",0) or 0,
            "dribbles_success":s.get("dribbles",{}).get("success",0) or 0,
            "yellow_cards":s.get("cards",{}).get("yellow",0) or 0}
    return jsonify({"status":"ok","player1":fmt(r1,p1),"player2":fmt(r2,p2)})

@app.errorhandler(500)
def server_error(e):
    log.exception("Unhandled exception")
    return jsonify({"status": "error", "message": str(e)}), 500

@app.errorhandler(404)
def not_found(e):
    return jsonify({"status": "error", "message": "Not found"}), 404

if __name__ == "__main__":
    app.run(debug=True, port=5000)