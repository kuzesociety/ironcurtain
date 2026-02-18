import requests
import json
import time
import os
import difflib
from pathlib import Path
from src.config import ODDS_API_KEY, ODDS_API_BASE, SPORT_KEY, REGIONS, MARKETS, ODDS_FORMAT, CACHE_DURATION_GAMES, CACHE_DURATION_PROPS

class MarketDataService:
    def __init__(self):
        self.cache_dir = Path("src/data/cache")
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.game_cache = {} # {game_id: {timestamp, props}}
        self.TEAM_NAME_MAP = {
            "ATL": "Atlanta Hawks", "BOS": "Boston Celtics", "BKN": "Brooklyn Nets",
            "CHA": "Charlotte Hornets", "CHI": "Chicago Bulls", "CLE": "Cleveland Cavaliers",
            "DAL": "Dallas Mavericks", "DEN": "Denver Nuggets", "DET": "Detroit Pistons",
            "GS": "Golden State Warriors", "HOU": "Houston Rockets", "IND": "Indiana Pacers",
            "LAC": "Los Angeles Clippers", "LAL": "Los Angeles Lakers", "MEM": "Memphis Grizzlies",
            "MIA": "Miami Heat", "MIL": "Milwaukee Bucks", "MIN": "Minnesota Timberwolves",
            "NO": "New Orleans Pelicans", "NY": "New York Knicks", "OKC": "Oklahoma City Thunder",
            "ORL": "Orlando Magic", "PHI": "Philadelphia 76ers", "PHX": "Phoenix Suns",
            "POR": "Portland Trail Blazers", "SAC": "Sacramento Kings", "SA": "San Antonio Spurs",
            "TOR": "Toronto Raptors", "UTAH": "Utah Jazz", "WSH": "Washington Wizards"
        }
        
    def _get_cache_path(self, key: str):
        return self.cache_dir / f"{key}.json"

    def _load_cache(self, key: str, duration: int):
        path = self._get_cache_path(key)
        if not path.exists():
            return None
            
        try:
            with open(path, 'r') as f:
                data = json.load(f)
                if time.time() - data['timestamp'] < duration:
                    return data['payload']
        except Exception:
            return None
        return None

    def _save_cache(self, key: str, payload: dict):
        path = self._get_cache_path(key)
        with open(path, 'w') as f:
            json.dump({'timestamp': time.time(), 'payload': payload}, f)

    def get_player_props(self, player_name: str, recent_avg: float, game_metadata: dict = None) -> dict:
        """
        Fetches real props if available from The-Odds-API.
        Falls back to estimation if API fails or no event found.
        """
        # 1. Try to find the event ID
        event_id = self._find_event_id(game_metadata)
        
        if event_id:
            # 2. Fetch props for event
            props_data = self._fetch_props_for_event(event_id)
            
            # 3. Extract line for player
            line_data = self._extract_player_line(props_data, player_name)
            
            if line_data:
                return {
                    "player": player_name,
                    "prop": "PTS",
                    "line": line_data['point'],
                    "odds": line_data['price'],
                    "is_estimated": False,
                    "bookmaker": line_data.get('bookmaker', 'Consensus')
                }

        # --- Fallback to Mock/Estimation ---
        # print(f"[Market] Fallback for {player_name}")
        base_line = round(recent_avg)
        variance = 0.5 if base_line % 1 == 0 else 0
        return {
            "player": player_name,
            "prop": "PTS",
            "line": base_line + variance,
            "odds": -110,
            "is_estimated": True
        }

    def _find_event_id(self, game_meta: dict):
        if not game_meta: return None
        
        # Cache active events list to avoid spamming the events endpoint
        events = self._load_cache("active_events", CACHE_DURATION_GAMES)
        if not events:
            url = f"{ODDS_API_BASE}/{SPORT_KEY}/events?apiKey={ODDS_API_KEY}"
            try:
                res = requests.get(url, timeout=5)
                if res.status_code == 200:
                    events = res.json()
                    self._save_cache("active_events", events)
                else:
                    print(f"[Market] API Error events: {res.status_code} {res.text}")
                    return None
            except Exception as e:
                print(f"[Market] API Error fetching events: {e}")
                return None
        
        if not events: return None

        # Match logic
        raw_home = game_meta.get('home_team', '')
        raw_vis = game_meta.get('visitor_team', '')
        
        # Translate abbreviations if possible
        full_home = self.TEAM_NAME_MAP.get(raw_home, raw_home)
        full_vis = self.TEAM_NAME_MAP.get(raw_vis, raw_vis)
        
        target_home = full_home.lower().replace('la ', '').replace('los angeles ', '')
        target_vis = full_vis.lower().replace('la ', '').replace('los angeles ', '')
        
        for event in events:
            api_home = event['home_team'].lower().replace('la ', '').replace('los angeles ', '')
            api_away = event['away_team'].lower().replace('la ', '').replace('los angeles ', '')
            
            # Fuzzy match keywords - bidirectional check
            # We check if (Home matches Home AND Vis matches Vis) OR (Home matches Vis AND Vis matches Home)
            # This handles cases where data sources might disagree on who is "home" (e.g. neutral sites) 
            # or just robust matching.
            
            home_match_home = target_home in api_home or api_home in target_home
            vis_match_away = target_vis in api_away or api_away in target_vis
            
            home_match_away = target_home in api_away or api_away in target_home
            vis_match_home = target_vis in api_home or api_home in target_vis
            
            if (home_match_home and vis_match_away) or (home_match_away and vis_match_home):
                # print(f"[Market] MATCH FOUND: {api_home} vs {api_away} (ID: {event['id']})")
                return event['id']
                
        # print(f"[Market] No event match found for {target_home} vs {target_vis}")
                
        print(f"[Market] No event match found for {target_home} vs {target_vis}")
        # print("Available API Events:", [(e['home_team'], e['away_team']) for e in events])
        return None

    def _fetch_props_for_event(self, event_id: str):
        cache_key = f"props_{event_id}"
        props = self._load_cache(cache_key, CACHE_DURATION_PROPS)
        
        if props: return props
        
        # Limit to specific bookmakers to reduce payload size if possible, 
        # but the API arg 'bookmakers' filters response.
        # We want major US books.
        bookmakers = "draftkings,fanduel,betmgm,caesars,pointsbetus"
        
        url = f"{ODDS_API_BASE}/{SPORT_KEY}/events/{event_id}/odds?regions={REGIONS}&markets={MARKETS}&oddsFormat={ODDS_FORMAT}&apiKey={ODDS_API_KEY}&bookmakers={bookmakers}"
        try:
            res = requests.get(url, timeout=5)
            if res.status_code == 200:
                props = res.json()
                self._save_cache(cache_key, props)
                return props
            else:
                print(f"API Error fetching props ({res.status_code}): {res.text}")
        except Exception as e:
            print(f"API Connection Error: {e}")
            
        return {}

    def _extract_player_line(self, props_data, player_name):
        if not props_data or 'bookmakers' not in props_data: return None
        
        # Priority list
        target_books = ['draftkings', 'fanduel', 'betmgm', 'caesars']
        
        best_book = None
        # Try to find a priority book
        for tb in target_books:
            msg_book = next((b for b in props_data['bookmakers'] if b['key'] == tb), None)
            if msg_book:
                best_book = msg_book
                break
        
        # Fallback to first available
        if not best_book and props_data['bookmakers']:
            best_book = props_data['bookmakers'][0]
            
        if not best_book: return None
        
        # Look for market
        points_market = next((m for m in best_book['markets'] if m['key'] == 'player_points'), None)
        if not points_market: return None
        
        # Match Player Name
        outcomes = points_market['outcomes']
        normalized_target = self._normalize_name(player_name)
        
        for outcome in outcomes:
            name = self._normalize_name(outcome.get('description', outcome.get('name', '')))
            
            # Substring match (e.g. "Luka" in "Luka Doncic") is risky. 
            # Better to check if all parts of target are in api name.
            target_parts = normalized_target.split()
            if all(part in name for part in target_parts):
                # We want the standard line (usually Over/Under have same point, or close)
                # We just take the first one (usually Over)
                return {
                    'point': outcome['point'], 
                    'price': outcome['price'],
                    'bookmaker': best_book['title']
                }
                    
        return None

    def _normalize_name(self, name: str) -> str:
        # removals: '.', "'", "jr", "sr", "iii"
        name = name.lower()
        for char in ['.', "'", "-"]:
            name = name.replace(char, '')
        name = name.replace(" jr", "").replace(" sr", "").replace(" iii", "")
        return name.strip()

    def get_team_implied_totals(self, game_id: str) -> dict:
        # For now, return mock to avoid another API call unless we really need it.
        # We can implement this later if "Top Notch" includes team totals from odds.
        total = 225
        spread = 4.5
        return {"home": (total/2) + (spread/2), "visitor": (total/2) - (spread/2)}

