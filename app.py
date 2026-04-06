"""
StatStriker — PL 2024/25
Backend rewritten for SportAPI7 (sportapi7.p.rapidapi.com)
Premier League unique tournament ID: 17
2024/25 Season ID: 61627
"""
import os, time, logging, json, math, random
from datetime import datetime, timezone
from flask import Flask, jsonify, render_template, request
from dotenv import load_dotenv
import requests

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__,
    template_folder=os.path.join(BASE_DIR, "templates"),
    static_folder=os.path.join(BASE_DIR, "static"))
logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)

API_KEY  = os.getenv("RAPIDAPI_KEY", "")
BASE_URL = "https://sportapi7.p.rapidapi.com/api/v1"
HEADERS  = {
    "x-rapidapi-key":  API_KEY,
    "x-rapidapi-host": "sportapi7.p.rapidapi.com",
    "Content-Type":    "application/json",
}

# Premier League IDs on SportAPI7 (SofaScore data)
PL_TOURNAMENT_ID = 17      # Premier League unique tournament
PL_SEASON_ID     = 61627   # 2024/25 season

# ── CACHE ─────────────────────────────────────────────────────────────────────
_cache = {}
def cget(k):
    e = _cache.get(k)
    if e and time.time() < e["x"]: return e["d"]
def cset(k, d, t): _cache[k] = {"d": d, "x": time.time() + t}

# ── API HELPER ────────────────────────────────────────────────────────────────
def api(path, params=None):
    url = BASE_URL + path
    try:
        r = requests.get(url, headers=HEADERS, params=params or {}, timeout=12)
        if r.status_code == 200:
            return r.json()
        log.warning(f"API {path} returned {r.status_code}: {r.text[:200]}")
        return {"error": True, "code": r.status_code}
    except Exception as e:
        log.error(f"API request failed: {e}")
        return {"error": True, "message": str(e)}

# ── IMAGE HELPERS ─────────────────────────────────────────────────────────────
def player_photo(pid):
    return f"https://api.sofascore.app/api/v1/player/{pid}/image" if pid else ""

def team_logo(tid):
    return f"https://api.sofascore.app/api/v1/team/{tid}/image" if tid else ""

# ── TEAM DATA ─────────────────────────────────────────────────────────────────
# SportAPI7 team IDs (SofaScore IDs)
TEAM_DATA = {
    "Manchester United": {
        "id": 35, "manager": "Ruben Amorim", "formation": "3-4-3",
        "style": "High press, vertical transitions, wing-backs key",
        "strengths": ["Set pieces", "Counter-attack", "Physical duels"],
        "weaknesses": ["Build-up under pressure", "Defensive errors"],
        "home_stadium": "Old Trafford", "stadium_capacity": 74310,
        "pos": 0.52, "press": 0.68, "def": 0.48, "pace": 0.65, "aerial": 0.72,
        "home_advantage": 0.62, "morale": 0.48,
    },
    "Manchester City": {
        "id": 17, "manager": "Pep Guardiola", "formation": "4-3-3",
        "style": "Possession-based, positional play, high defensive line",
        "strengths": ["Possession control", "Pressing triggers", "Set-piece routines"],
        "weaknesses": ["Pace in behind", "Injury-hit squad"],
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
        "id": 44, "manager": "Arne Slot", "formation": "4-3-3",
        "style": "High tempo, vertical pressing, direct transitions",
        "strengths": ["Counter-press", "Wide play", "Clinical finishing"],
        "weaknesses": ["Depth in midfield", "Set-piece defence"],
        "home_stadium": "Anfield", "stadium_capacity": 61276,
        "pos": 0.65, "press": 0.90, "def": 0.32, "pace": 0.88, "aerial": 0.62,
        "home_advantage": 0.78, "morale": 0.88,
    },
    "Chelsea": {
        "id": 38, "manager": "Enzo Maresca", "formation": "4-2-3-1",
        "style": "Possession, positional rotations, high line",
        "strengths": ["Squad depth", "Technical quality", "Wide options"],
        "weaknesses": ["Consistency", "Defensive shape"],
        "home_stadium": "Stamford Bridge", "stadium_capacity": 40343,
        "pos": 0.68, "press": 0.72, "def": 0.38, "pace": 0.75, "aerial": 0.60,
        "home_advantage": 0.63, "morale": 0.62,
    },
    "Tottenham Hotspur": {
        "id": 33, "manager": "Ange Postecoglou", "formation": "4-3-3",
        "style": "High press, attacking intent, positional play",
        "strengths": ["Attack quality", "High press", "Son and Kulusevski"],
        "weaknesses": ["Defensive vulnerability", "Injury problems"],
        "home_stadium": "Tottenham Hotspur Stadium", "stadium_capacity": 62850,
        "pos": 0.62, "press": 0.80, "def": 0.42, "pace": 0.80, "aerial": 0.60,
        "home_advantage": 0.65, "morale": 0.52,
    },
    "Newcastle United": {
        "id": 39, "manager": "Eddie Howe", "formation": "4-3-3",
        "style": "High press, direct, physical, fast transitions",
        "strengths": ["Press intensity", "Physical duels", "Gordon and Isak"],
        "weaknesses": ["Depth", "European schedule fatigue"],
        "home_stadium": "St. James' Park", "stadium_capacity": 52305,
        "pos": 0.55, "press": 0.75, "def": 0.40, "pace": 0.78, "aerial": 0.72,
        "home_advantage": 0.72, "morale": 0.70,
    },
    "Aston Villa": {
        "id": 40, "manager": "Unai Emery", "formation": "4-2-3-1",
        "style": "Organised, counter-attack, set-piece threats",
        "strengths": ["Set pieces", "Watkins movement", "Defensive solidity"],
        "weaknesses": ["Away form", "Depth issues"],
        "home_stadium": "Villa Park", "stadium_capacity": 42785,
        "pos": 0.58, "press": 0.70, "def": 0.38, "pace": 0.72, "aerial": 0.70,
        "home_advantage": 0.67, "morale": 0.72,
    },
    "Brighton": {
        "id": 211, "manager": "Fabian Hurzeler", "formation": "4-2-3-1",
        "style": "Possession, positional play, pressing triggers",
        "strengths": ["Pressing system", "Technical midfield", "Young talent"],
        "weaknesses": ["Clinical finishing", "Losing key players"],
        "home_stadium": "Amex Stadium", "stadium_capacity": 31800,
        "pos": 0.70, "press": 0.78, "def": 0.35, "pace": 0.68, "aerial": 0.58,
        "home_advantage": 0.62, "morale": 0.65,
    },
    "Fulham": {
        "id": 43, "manager": "Marco Silva", "formation": "4-2-3-1",
        "style": "Compact, counter-attack, direct",
        "strengths": ["Defensive organisation", "Rodrigo Muniz"],
        "weaknesses": ["Lack of depth", "European-level quality"],
        "home_stadium": "Craven Cottage", "stadium_capacity": 25700,
        "pos": 0.52, "press": 0.58, "def": 0.50, "pace": 0.65, "aerial": 0.65,
        "home_advantage": 0.60, "morale": 0.65,
    },
    "Nottingham Forest": {
        "id": 14, "manager": "Nuno Espirito Santo", "formation": "4-2-3-1",
        "style": "Compact, defensive, counter-attack",
        "strengths": ["Defensive shape", "Set pieces", "Home form"],
        "weaknesses": ["Build-up quality", "Away form"],
        "home_stadium": "City Ground", "stadium_capacity": 30445,
        "pos": 0.45, "press": 0.60, "def": 0.58, "pace": 0.68, "aerial": 0.68,
        "home_advantage": 0.70, "morale": 0.72,
    },
    "Brentford": {
        "id": 50, "manager": "Thomas Frank", "formation": "4-3-3",
        "style": "Direct, set-piece specialists, physical",
        "strengths": ["Set pieces", "Long balls", "Physical presence"],
        "weaknesses": ["Quality against top teams"],
        "home_stadium": "Gtech Community Stadium", "stadium_capacity": 17250,
        "pos": 0.48, "press": 0.72, "def": 0.45, "pace": 0.68, "aerial": 0.75,
        "home_advantage": 0.65, "morale": 0.62,
    },
    "Crystal Palace": {
        "id": 7, "manager": "Oliver Glasner", "formation": "4-2-3-1",
        "style": "Compact, quick transitions, Eze creativity",
        "strengths": ["Individual quality", "Counter-attack", "Eze creativity"],
        "weaknesses": ["Defensive errors", "Away form"],
        "home_stadium": "Selhurst Park", "stadium_capacity": 25486,
        "pos": 0.45, "press": 0.60, "def": 0.50, "pace": 0.75, "aerial": 0.65,
        "home_advantage": 0.65, "morale": 0.60,
    },
    "Everton": {
        "id": 48, "manager": "Sean Dyche", "formation": "4-4-2",
        "style": "Compact, direct, physical, defensive first",
        "strengths": ["Defensive organisation", "Set pieces", "Fighting spirit"],
        "weaknesses": ["Attack quality", "Consistency"],
        "home_stadium": "Goodison Park", "stadium_capacity": 39414,
        "pos": 0.45, "press": 0.58, "def": 0.58, "pace": 0.60, "aerial": 0.72,
        "home_advantage": 0.63, "morale": 0.50,
    },
    "West Ham United": {
        "id": 37, "manager": "Julen Lopetegui", "formation": "4-2-3-1",
        "style": "Structured, set pieces, physical",
        "strengths": ["Set pieces", "Physical players", "Bowen quality"],
        "weaknesses": ["Consistency", "Away form"],
        "home_stadium": "London Stadium", "stadium_capacity": 62500,
        "pos": 0.50, "press": 0.58, "def": 0.50, "pace": 0.65, "aerial": 0.68,
        "home_advantage": 0.60, "morale": 0.50,
    },
    "Wolverhampton Wanderers": {
        "id": 3, "manager": "Gary O'Neil", "formation": "4-2-3-1",
        "style": "Compact, counter-attack, physical duels",
        "strengths": ["Counter-attack", "Cunha quality", "Defensive shape"],
        "weaknesses": ["Goals scored", "Depth"],
        "home_stadium": "Molineux", "stadium_capacity": 31750,
        "pos": 0.48, "press": 0.60, "def": 0.52, "pace": 0.70, "aerial": 0.65,
        "home_advantage": 0.60, "morale": 0.48,
    },
    "Ipswich Town": {
        "id": 1073, "manager": "Kieran McKenna", "formation": "4-3-3",
        "style": "High energy, pressing, direct football",
        "strengths": ["Team spirit", "Pressing", "Set pieces"],
        "weaknesses": ["Premier League experience", "Individual quality"],
        "home_stadium": "Portman Road", "stadium_capacity": 30311,
        "pos": 0.48, "press": 0.65, "def": 0.52, "pace": 0.65, "aerial": 0.65,
        "home_advantage": 0.60, "morale": 0.55,
    },
    "Leicester City": {
        "id": 31, "manager": "Steve Cooper", "formation": "4-2-3-1",
        "style": "Compact, counter-attack",
        "strengths": ["Team organisation"],
        "weaknesses": ["Promotion hangover", "Premier League quality gap"],
        "home_stadium": "King Power Stadium", "stadium_capacity": 32261,
        "pos": 0.48, "press": 0.58, "def": 0.52, "pace": 0.68, "aerial": 0.63,
        "home_advantage": 0.60, "morale": 0.48,
    },
    "Southampton": {
        "id": 45, "manager": "Ivan Juric", "formation": "3-4-2-1",
        "style": "Defensive, compact, difficult to beat",
        "strengths": ["Team organisation", "Set pieces"],
        "weaknesses": ["Attack quality", "Promotion adjustment"],
        "home_stadium": "St. Mary's Stadium", "stadium_capacity": 32384,
        "pos": 0.45, "press": 0.55, "def": 0.55, "pace": 0.62, "aerial": 0.63,
        "home_advantage": 0.58, "morale": 0.40,
    },
}

ALL_TEAMS = sorted(TEAM_DATA.keys())

KNOWN_INJURIES = {
    "Manchester United": [
        {"player": "Luke Shaw",        "type": "injury", "status": "Long-term"},
        {"player": "Leny Yoro",        "type": "injury", "status": "Long-term"},
    ],
    "Manchester City": [
        {"player": "Rodri",            "type": "injury", "status": "Season-ending"},
        {"player": "Kevin De Bruyne",  "type": "injury", "status": "Doubtful"},
    ],
    "Arsenal": [
        {"player": "Bukayo Saka",      "type": "injury", "status": "Doubtful"},
    ],
    "Liverpool": [],
    "Chelsea": [
        {"player": "Romeo Lavia",      "type": "injury", "status": "Doubtful"},
    ],
}

WEATHER_FACTORS = {
    "clear":      {"pace_mod": 1.05,  "possession_mod": 1.05, "error_mod": 0.95, "label": "Clear skies"},
    "cloudy":     {"pace_mod": 1.00,  "possession_mod": 1.00, "error_mod": 1.00, "label": "Overcast"},
    "rain":       {"pace_mod": 0.92,  "possession_mod": 0.88, "error_mod": 1.18, "label": "Rainy"},
    "heavy_rain": {"pace_mod": 0.85,  "possession_mod": 0.80, "error_mod": 1.35, "label": "Heavy rain"},
    "snow":       {"pace_mod": 0.78,  "possession_mod": 0.72, "error_mod": 1.45, "label": "Snowy"},
    "wind":       {"pace_mod": 0.90,  "possession_mod": 0.85, "error_mod": 1.15, "label": "Windy"},
    "hot":        {"pace_mod": 0.88,  "possession_mod": 0.95, "error_mod": 1.05, "label": "Hot & humid"},
}

TIME_FACTORS = {
    "afternoon": {"atmos_mod": 0.98, "label": "Afternoon"},
    "evening":   {"atmos_mod": 1.05, "label": "Evening (prime time)"},
    "night":     {"atmos_mod": 1.03, "label": "Night"},
}

# ── AI PREDICTION ENGINE ──────────────────────────────────────────────────────
def run_prediction(home_team, away_team, venue, weather, time_of_day,
                   home_form, away_form, neutral=False):
    h = TEAM_DATA.get(home_team, {})
    a = TEAM_DATA.get(away_team, {})
    if not h or not a:
        return None

    W = WEATHER_FACTORS.get(weather, WEATHER_FACTORS["clear"])
    T = TIME_FACTORS.get(time_of_day, TIME_FACTORS["evening"])

    def team_score(t):
        return (t["pos"]*0.25 + t["press"]*0.25 +
                (1-t["def"])*0.20 + t["pace"]*0.15 + t["aerial"]*0.15)

    h_base = team_score(h)
    a_base = team_score(a)

    def form_score(form_str):
        pts = {"W": 3, "D": 1, "L": 0}
        weights = [0.10, 0.15, 0.20, 0.25, 0.30]
        chars = [c for c in form_str.upper() if c in ("W","D","L")][-5:]
        if not chars: return 0.50
        score = sum(pts.get(c,0) * weights[i] for i,c in enumerate(chars))
        return min(score / 3.0, 1.0)

    h_form = form_score(home_form)
    a_form = form_score(away_form)

    is_home_ground = (venue.lower() in home_team.lower() or
                     h.get("home_stadium","").lower() in venue.lower() or
                     venue == h.get("home_stadium",""))

    if neutral:
        home_adv = 0.0
    elif is_home_ground:
        home_adv = h.get("home_advantage", 0.62) - 0.50
    else:
        home_adv = -0.05

    h_weather = (W["pace_mod"]*h["pace"]*0.4 + W["possession_mod"]*h["pos"]*0.4 +
                 W["error_mod"]*(1-h["def"])*0.2)
    a_weather = (W["pace_mod"]*a["pace"]*0.4 + W["possession_mod"]*a["pos"]*0.4 +
                 W["error_mod"]*(1-a["def"])*0.2)

    tactic_mod = 0.0
    if h["press"] > 0.75 and a["pos"] > 0.70: tactic_mod += 0.06
    if a["press"] > 0.75 and h["pos"] > 0.70: tactic_mod -= 0.06
    if h["aerial"] > 0.70 and weather in ("rain","heavy_rain","wind"): tactic_mod += 0.04
    if a["aerial"] > 0.70 and weather in ("rain","heavy_rain","wind"): tactic_mod -= 0.04
    if a["pace"] > 0.78 and h["def"] < 0.35: tactic_mod -= 0.05
    if h["pace"] > 0.78 and a["def"] < 0.35: tactic_mod += 0.05

    h_injuries = KNOWN_INJURIES.get(home_team, [])
    a_injuries = KNOWN_INJURIES.get(away_team, [])
    h_morale = h.get("morale", 0.60) - 0.02 * min(len(h_injuries), 4)
    a_morale = a.get("morale", 0.60) - 0.02 * min(len(a_injuries), 4)

    atmos = T["atmos_mod"]
    WEIGHTS = {"base":0.25,"form":0.28,"home":0.12,"weather":0.10,"tactic":0.10,"morale":0.15}

    h_composite = (h_base*WEIGHTS["base"] + h_form*WEIGHTS["form"] +
                   (0.5+home_adv)*WEIGHTS["home"] + h_weather*WEIGHTS["weather"] +
                   (0.5+tactic_mod*0.5)*WEIGHTS["tactic"] + h_morale*WEIGHTS["morale"]) * atmos

    a_composite = (a_base*WEIGHTS["base"] + a_form*WEIGHTS["form"] +
                   0.5*WEIGHTS["home"] + a_weather*WEIGHTS["weather"] +
                   (0.5-tactic_mod*0.5)*WEIGHTS["tactic"] + a_morale*WEIGHTS["morale"]) * atmos

    diff = h_composite - a_composite
    h_win_p = max(0.08, min(0.82, 1/(1+math.exp(-8*(diff-0.0)))))
    draw_p  = max(0.10, min(0.35, 0.27*(1-abs(h_win_p-0.50)*1.5)))
    a_win_p = max(0.05, 1.0-h_win_p-draw_p)
    total   = h_win_p+draw_p+a_win_p
    h_win_p/=total; draw_p/=total; a_win_p/=total

    h_xg = round(max(0.3, h["pos"]*0.8+h["press"]*0.6+h_form*1.2+home_adv*0.8+W["pace_mod"]*0.4-a["def"]*0.9), 1)
    a_xg = round(max(0.2, a["pos"]*0.7+a["press"]*0.5+a_form*1.1+W["pace_mod"]*0.4-h["def"]*0.8), 1)
    h_g  = min(5, max(0, round(h_xg*random.uniform(0.7,1.3)*(1+home_adv*0.3))))
    a_g  = min(5, max(0, round(a_xg*random.uniform(0.7,1.3))))
    if h_win_p>0.55 and h_g<=a_g: h_g=a_g+1
    elif a_win_p>0.55 and a_g<=h_g: a_g=h_g+1

    factors = []
    if weather in ("rain","heavy_rain","wind","snow"):
        if h["aerial"]>a["aerial"]:
            factors.append(f"{W['label']} conditions favour {home_team}'s physical approach over {away_team}'s technical game.")
        elif a["pos"]>0.70:
            factors.append(f"{W['label']} will significantly disrupt {away_team}'s possession system — expect more long balls and errors.")
        else:
            factors.append(f"{W['label']} conditions will test both sides — likely a scrappy, physical contest.")

    if h["press"]>0.78 and a["pos"]>0.68:
        factors.append(f"{h['manager']}'s high-press is designed to disrupt {a['manager']}'s build-up play at {away_team}. Turnovers in dangerous areas expected.")
    elif a["press"]>0.78 and h["pos"]>0.68:
        factors.append(f"{a['manager']}'s high-press from {away_team} could force {home_team} into mistakes — {h['manager']} must bypass the press quickly.")

    if h_form>0.70: factors.append(f"{home_team} arrive in excellent form — confidence is high going into this fixture.")
    elif h_form<0.35: factors.append(f"{home_team} are struggling for consistency — their recent form is a serious concern.")
    if a_form>0.70: factors.append(f"{away_team} are in strong form and will be no pushovers, even away from home.")
    elif a_form<0.35: factors.append(f"{away_team}'s poor recent form adds pressure — {a['manager']} needs a response from his squad.")

    if h_injuries:
        names = ", ".join(i["player"] for i in h_injuries[:2])
        factors.append(f"{home_team} are dealing with injury concerns — notably {names}.")
    if a_injuries:
        names = ", ".join(i["player"] for i in a_injuries[:2])
        factors.append(f"{away_team} have fitness doubts over {names}.")
    if is_home_ground:
        factors.append(f"Playing at {venue} gives {home_team} a significant psychological advantage — the crowd will be a 12th man.")
    if time_of_day == "evening":
        factors.append("An evening kick-off under the lights — prime time football often brings elevated intensity from star players.")
    factors.append(f"Tactically: {h['manager']}'s {h['formation']} ({h['style']}) vs {a['manager']}'s {a['formation']} ({a['style']}). The key battle will be in midfield.")

    if h_win_p>0.55:
        verdict = f"{home_team} are the clear favourites. Home advantage, current form, and tactical matchup all point in their direction."
    elif a_win_p>0.55:
        verdict = f"Despite being away, {away_team} are favoured — their superior form and quality should be enough to take all three points."
    else:
        verdict = "This is an extremely tight contest. A moment of individual quality or a set-piece could be the difference."

    return {
        "home_team": home_team, "away_team": away_team,
        "venue": venue, "weather": W["label"], "time_of_day": T["label"],
        "home_manager": h["manager"], "away_manager": a["manager"],
        "home_formation": h["formation"], "away_formation": a["formation"],
        "home_win": round(h_win_p*100,1), "draw": round(draw_p*100,1), "away_win": round(a_win_p*100,1),
        "predicted_score": f"{h_g} – {a_g}",
        "home_xg": h_xg, "away_xg": a_xg,
        "home_form_score": round(h_form*100), "away_form_score": round(a_form*100),
        "home_form_actual": list(home_form), "away_form_actual": list(away_form),
        "home_injuries": h_injuries, "away_injuries": a_injuries,
        "key_factors": factors, "verdict": verdict,
        "component_scores": {
            "home": {"base":round(h_base*100,1),"form":round(h_form*100,1),"weather_impact":round(h_weather*100,1),"morale":round(h_morale*100,1)},
            "away": {"base":round(a_base*100,1),"form":round(a_form*100,1),"weather_impact":round(a_weather*100,1),"morale":round(a_morale*100,1)},
        }
    }

# ── FORM FETCHER via SportAPI7 ────────────────────────────────────────────────
GW_CUTOFF_DATES = {
    1:"2024-08-19",2:"2024-08-26",3:"2024-09-02",4:"2024-09-16",5:"2024-09-23",
    6:"2024-09-30",7:"2024-10-07",8:"2024-10-21",9:"2024-10-28",10:"2024-11-04",
    11:"2024-11-11",12:"2024-11-25",13:"2024-12-02",14:"2024-12-05",15:"2024-12-09",
    16:"2024-12-16",17:"2024-12-23",18:"2024-12-27",19:"2024-12-30",20:"2025-01-06",
    21:"2025-01-20",22:"2025-01-27",23:"2025-02-03",24:"2025-02-17",25:"2025-02-24",
    26:"2025-03-03",27:"2025-03-10",28:"2025-03-17",29:"2025-04-01",30:"2025-04-07",
    31:"2025-04-14",32:"2025-04-21",33:"2025-04-28",34:"2025-05-05",35:"2025-05-12",
    36:"2025-05-19",37:"2025-05-25",38:"2025-05-26",
}

def fetch_form_for_gw(team_id: int, gw: int) -> dict:
    """Fetch last 5 PL results for a team before a given gameweek using SportAPI7."""
    ck = f"form_{team_id}_gw{gw}"
    if (c := cget(ck)): return c

    if gw <= 1:
        result = {"results": [], "available": False, "count": 0}
        cset(ck, result, 3600)
        return result

    max_possible = min(gw - 1, 5)

    # Use team events endpoint — get last matches for this team
    d = api(f"/team/{team_id}/events/last/0")
    if d.get("error"):
        result = {"results": [], "available": False, "count": 0}
        cset(ck, result, 3600)
        return result

    cutoff = GW_CUTOFF_DATES.get(gw, "2025-05-26")
    results = []

    events = d.get("events", [])
    # Filter to PL only and before cutoff
    pl_events = []
    for ev in events:
        tour = ev.get("tournament", {}).get("uniqueTournament", {})
        if tour.get("id") != PL_TOURNAMENT_ID:
            continue
        start_ts = ev.get("startTimestamp", 0)
        start_dt = datetime.fromtimestamp(start_ts, tz=timezone.utc).strftime("%Y-%m-%d")
        if start_dt >= cutoff:
            continue
        pl_events.append(ev)

    # Sort by date descending, take last max_possible
    pl_events.sort(key=lambda e: e.get("startTimestamp", 0), reverse=True)
    pl_events = pl_events[:max_possible]
    pl_events.reverse()  # oldest first

    for ev in pl_events:
        home = ev.get("homeTeam", {})
        away = ev.get("awayTeam", {})
        hs   = ev.get("homeScore", {}).get("current", 0) or 0
        as_  = ev.get("awayScore", {}).get("current", 0) or 0
        is_home = (home.get("id") == team_id)
        team_g = hs if is_home else as_
        opp_g  = as_ if is_home else hs
        if team_g > opp_g:   results.append("W")
        elif team_g < opp_g: results.append("L")
        else:                results.append("D")

    out = {"results": results, "available": True, "count": len(results)}
    cset(ck, out, 3600)
    return out

# ── ROUTES ────────────────────────────────────────────────────────────────────
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/teams")
def teams():
    return jsonify({"status":"ok","teams":ALL_TEAMS,"data":
        {k:{"manager":v["manager"],"formation":v["formation"],
            "home_stadium":v["home_stadium"],"id":v["id"]}
         for k,v in TEAM_DATA.items()}})

@app.route("/api/squad/<int:team_id>")
def squad(team_id):
    """Get squad players for a team using SportAPI7."""
    ck = f"squad_{team_id}"
    if (c := cget(ck)): return jsonify(c)

    d = api(f"/team/{team_id}/players")
    if d.get("error"):
        return jsonify({"status":"error","message":"Could not fetch squad"}), 500

    players = []
    for item in (d.get("players") or []):
        p = item.get("player", {})
        pos_map = {1:"Goalkeeper", 2:"Defender", 3:"Midfielder", 4:"Attacker"}
        pos = pos_map.get(p.get("position"), "Unknown")
        players.append({
            "id":          p.get("id"),
            "name":        p.get("name",""),
            "photo":       player_photo(p.get("id")),
            "age":         p.get("age"),
            "nationality": p.get("country", {}).get("name",""),
            "position":    pos,
            "number":      p.get("shirtNumber"),
            "appearances": 0,
            "goals":       0,
            "assists":     0,
            "rating":      None,
        })

    pos_order = {"Goalkeeper":0,"Defender":1,"Midfielder":2,"Attacker":3,"Unknown":4}
    players.sort(key=lambda p: (pos_order.get(p["position"],4), p["name"]))
    out = {"status":"ok","team_id":team_id,"players":players,"count":len(players)}
    cset(ck, out, 3600)
    return jsonify(out)

@app.route("/api/player/<int:pid>")
def player_solo(pid):
    """Single player stats via SportAPI7 season statistics."""
    ck = f"player_solo_{pid}"
    if (c := cget(ck)): return jsonify(c)

    # Get player details
    pd_ = api(f"/player/{pid}")
    if pd_.get("error"):
        return jsonify({"status":"error","message":"Player not found"}), 404

    p = pd_.get("player", {})

    # Get season statistics for PL 2024/25
    sd = api(f"/player/{pid}/unique-tournament/{PL_TOURNAMENT_ID}/season/{PL_SEASON_ID}/statistics/overall")

    stats = {}
    if not sd.get("error"):
        stats = sd.get("statistics", {})

    # Get last ratings
    rd = api(f"/player/{pid}/ratings", {"tournamentId": PL_TOURNAMENT_ID, "seasonId": PL_SEASON_ID})
    avg_rating = 0
    if not rd.get("error"):
        ratings = rd.get("ratings", {}).get("ratings", [])
        if ratings:
            vals = [r.get("rating",0) for r in ratings if r.get("rating")]
            avg_rating = round(sum(vals)/len(vals), 2) if vals else 0

    team_name = p.get("team", {}).get("name","") or ""
    team_id_  = p.get("team", {}).get("id")

    out = {"status":"ok","data":{
        "player":{
            "id":pid,
            "name":p.get("name",""),
            "age":p.get("age"),
            "nationality": p.get("country",{}).get("name",""),
            "photo": player_photo(pid),
            "height": p.get("height",""),
        },
        "team": team_name,
        "team_logo": team_logo(team_id_),
        "season":"2024/25",
        "stats":{
            "appearances":   stats.get("appearances",0) or 0,
            "minutes":       stats.get("minutesPlayed",0) or 0,
            "rating":        avg_rating or stats.get("rating",0) or "—",
            "position":      {1:"Goalkeeper",2:"Defender",3:"Midfielder",4:"Attacker"}.get(p.get("position"),""),
            "goals":         stats.get("goals",0) or 0,
            "assists":       stats.get("goalAssist",0) or 0,
            "xG":            round(float(stats.get("expectedGoals",0) or 0), 2),
            "shots_total":   stats.get("totalShots",0) or 0,
            "shots_on_target":stats.get("shotsOnTarget",0) or 0,
            "pass_accuracy": round(float(stats.get("accuratePassesPercentage",0) or 0), 1),
            "key_passes":    stats.get("keyPasses",0) or 0,
            "dribbles_success": stats.get("successfulDribbles",0) or 0,
            "yellow_cards":  stats.get("yellowCards",0) or 0,
            "red_cards":     stats.get("redCards",0) or 0,
        }
    }}
    cset(ck, out, 1800)
    return jsonify(out)

@app.route("/api/compare")
def compare():
    p1 = request.args.get("p1")
    p2 = request.args.get("p2")
    if not p1 or not p2:
        return jsonify({"status":"error","message":"Both IDs required"}), 400

    from concurrent.futures import ThreadPoolExecutor

    def load_player(pid):
        pid = int(pid)
        # Details
        pd_ = api(f"/player/{pid}")
        p   = pd_.get("player", {}) if not pd_.get("error") else {}
        # Stats
        sd  = api(f"/player/{pid}/unique-tournament/{PL_TOURNAMENT_ID}/season/{PL_SEASON_ID}/statistics/overall")
        stats = sd.get("statistics", {}) if not sd.get("error") else {}
        team_name = p.get("team",{}).get("name","")
        pos_map   = {1:"Goalkeeper",2:"Defender",3:"Midfielder",4:"Attacker"}
        return {
            "name":     p.get("name",""),
            "photo":    player_photo(pid),
            "team":     team_name,
            "position": pos_map.get(p.get("position"),""),
            "season":   "2024/25",
            "goals":         stats.get("goals",0) or 0,
            "assists":       stats.get("goalAssist",0) or 0,
            "xG":            round(float(stats.get("expectedGoals",0) or 0),2),
            "appearances":   stats.get("appearances",0) or 0,
            "minutes":       stats.get("minutesPlayed",0) or 0,
            "rating":        round(float(stats.get("rating",0) or 0),2),
            "pass_accuracy": round(float(stats.get("accuratePassesPercentage",0) or 0),1),
            "key_passes":    stats.get("keyPasses",0) or 0,
            "shots_on_target": stats.get("shotsOnTarget",0) or 0,
            "dribbles_success": stats.get("successfulDribbles",0) or 0,
            "yellow_cards":  stats.get("yellowCards",0) or 0,
        }

    with ThreadPoolExecutor(max_workers=2) as ex:
        f1 = ex.submit(load_player, p1)
        f2 = ex.submit(load_player, p2)
        r1, r2 = f1.result(), f2.result()

    return jsonify({"status":"ok","player1":r1,"player2":r2})

@app.route("/api/form/<int:team_id>/gw/<int:gw>")
def team_form(team_id, gw):
    if gw < 1 or gw > 38:
        return jsonify({"status":"error","message":"Invalid gameweek (1-38)"}), 400
    data = fetch_form_for_gw(team_id, gw)
    return jsonify({"status":"ok","form":data.get("results",[]),
                    "available":data.get("available",True),
                    "count":data.get("count",0),
                    "team_id":team_id,"gw":gw})

@app.route("/api/predict", methods=["POST"])
def predict():
    body        = request.json or {}
    home_team   = body.get("home_team","")
    away_team   = body.get("away_team","")
    venue       = body.get("venue", TEAM_DATA.get(home_team,{}).get("home_stadium",""))
    weather     = body.get("weather","clear")
    time_of_day = body.get("time_of_day","evening")
    gw          = body.get("gw")
    neutral     = body.get("neutral", False)

    if gw:
        home_id = TEAM_DATA.get(home_team,{}).get("id")
        away_id = TEAM_DATA.get(away_team,{}).get("id")
        fh = fetch_form_for_gw(home_id, int(gw)) if home_id else {}
        fa = fetch_form_for_gw(away_id, int(gw)) if away_id else {}
        home_form = "".join(fh.get("results",[])) or body.get("home_form","WWDLW")
        away_form = "".join(fa.get("results",[])) or body.get("away_form","WDWLW")
    else:
        home_form = body.get("home_form","WWDLW")
        away_form = body.get("away_form","WDWLW")

    if not home_team or not away_team:
        return jsonify({"status":"error","message":"Both teams required"}), 400
    if home_team == away_team:
        return jsonify({"status":"error","message":"Teams must be different"}), 400

    result = run_prediction(home_team, away_team, venue, weather,
                            time_of_day, home_form, away_form, neutral)
    if not result:
        return jsonify({"status":"error","message":"Invalid team name"}), 400
    return jsonify({"status":"ok","result":result})

@app.errorhandler(500)
def server_error(e):
    log.exception("Unhandled exception")
    return jsonify({"status":"error","message":str(e)}), 500

@app.errorhandler(404)
def not_found(e):
    return jsonify({"status":"error","message":"Not found"}), 404

if __name__ == "__main__":
    app.run(debug=True, port=5000)
