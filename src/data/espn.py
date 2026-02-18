from nba_api.stats.static import players
from typing import List, Dict, Optional
import requests
import pandas as pd
from datetime import datetime, timedelta
class ESPNDataManager:
    def __init__(self):
        self.base_url = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba"
        self.web_url = "https://site.web.api.espn.com/apis/common/v3/sports/basketball/nba"
        self.player_index = []
        # Map some common NBA IDs to ESPN or just rely on string matching
        # We will use ESPN IDs internally for this session.

    def search_players(self, query: str) -> List[Dict]:
        """
        Searches for active players using nba_api.
        Returns list of {id, name, team}.
        Note: nba_api uses NBA IDs. ESPN API uses ESPN IDs.
        For this prototype, we'll try to use the NBA ID and hope the ESPN API 
        endpoint accepts it or we can resolve it. 
        Wait, earlier we saw ESPN IDs (e.g., 4432816 for LaMelo).
        NBA ID for LaMelo is 1630163.
        
        CRITICAL: The existing system uses ESPN IDs.
        If we use nba_api to search, we get NBA IDs.
        The /player/{id}/audit endpoint calls `get_player_gamelog` in ESPNDataManager.
        Let's check `get_player_gamelog`. It uses `web_url` with `player/{id}/gamelog`.
        If that endpoint requires ESPN ID, then NBA ID won't work.
        
        Let's verify if ESPN API has a player search endpoint.
        Format: http://site.api.espn.com/apis/site/v2/sports/basketball/nba/teams/{team_id}/roster works.
        Specific player search?
        http://site.api.espn.com/apis/site/v2/sports/basketball/nba/athletes?limit=1000&active=true
        
        Let's try to stick to ESPN API for consistency if possible.
        Using `http://site.api.espn.com/apis/site/v2/sports/basketball/nba/athletes?name={query}` doesn't standardly exist publicly documented.
        
        Fallback: Use `nba_api` for search, but then we need a way to map NBA ID -> ESPN ID?
        Or, we iterate through ALL rosters in ESPN and cache them? That's slow.
        
        Actually, `get_player_gamelog` in `espn.py` uses:
        f"{self.web_url}/athletes/{player_id}/gamelog"
        
        Let's assume for a moment we can find an ESPN ID search.
        Endpoint: `https://site.web.api.espn.com/apis/search/v2?limit=10&q={query}&type=player&sport=basketball&league=nba`
        
        Let's implement `search_players` using this ESPN Search API.
        """
        try:
             print(f"SEARCH QUERY RECEIVED: '{query}'")
             url = f"https://site.api.espn.com/apis/search/v2?limit=5&q={query}&type=player&sport=basketball&league=nba"
             # Actual working endpoint often used:
             # http://site.api.espn.com/apis/common/v3/search?region=us&lang=en&q={query}&limit=5&type=player&sport=basketball&league=nba
             
             # Let's try the common v3 one.
             # Switch to search/v2 which might be more reliable for specific filtering
             search_url = "https://site.api.espn.com/apis/search/v2"
             params = {
                 "limit": 5,
                 "q": query,
                 "type": "player",
                 "sport": "basketball",
                 "league": "nba"
             }
             r = requests.get(search_url, params=params, timeout=5)
             data = r.json()
             
             results = []
             # API returns 'items', not 'results'
             for item in data.get('items', []):
                 # Structure: {id: "1966", displayName: "LeBron James", ...}
                 results.append({
                     "id": item.get('id'),
                     "name": item.get('displayName'),
                     "team": "NBA" # Detailed team info not always in search summary
                 })
             return results
             return results
             
        except Exception as e:
            print(f"Search failed: {e}")
            return []

    def get_player_info(self, player_id: int) -> Dict:
        """
        Fetches basic player info (name, team) by ID.
        """
        try:
            url = f"{self.web_url}/athletes/{player_id}"
            r = requests.get(url, timeout=5)
            if r.status_code == 200:
                data = r.json()
                athlete = data.get('athlete', {})
                return {
                    "id": athlete.get('id'),
                    "name": athlete.get('displayName'),
                    "team": athlete.get('team', {}).get('displayName', 'Free Agent')
                }
        except Exception as e:
            print(f"Player Info Error: {e}")
        
        return {"id": player_id, "name": "Unknown Player", "team": "UNK"}

    def get_todays_games(self, days_ahead: int = 2) -> List[Dict]:
        active_games = []
        today = datetime.now()
        
        for i in range(days_ahead + 1):
            target_date = today + timedelta(days=i)
            # ESPN expects YYYYMMDD
            date_str = target_date.strftime('%Y%m%d')
            display_date = target_date.strftime('%a, %b %d')
            if i == 0: display_date = "TODAY"
            elif i == 1: display_date = "TOMORROW"
            
            try:
                url = f"{self.base_url}/scoreboard?dates={date_str}"
                r = requests.get(url, timeout=5)
                data = r.json()
                
                events = data.get('events', [])
                for ev in events:
                    game_id = ev['id']
                    date = ev['date'] # "2026-02-18T00:00Z"
                    status = ev['status']['type']['state'] # pre, in, post
                    
                    competitors = ev['competitions'][0]['competitors']
                    home = next((t for t in competitors if t['homeAway'] == 'home'), None)
                    visitor = next((t for t in competitors if t['homeAway'] == 'away'), None)
                    
                    if home and visitor:
                         # Extract Odds
                         odds_data = {}
                         try:
                             # competitions -> odds -> [0]
                             odds_list = ev['competitions'][0].get('odds', [])
                             if odds_list:
                                 # Usually the first provider is the main one (ESPN Bet / DraftKings)
                                 idx = 0 
                                 # We could loop to find "DraftKings" if needed, but [0] is standard
                                 o = odds_list[0]
                                 
                                 # SPREAD
                                 # home/away inside pointSpread
                                 ps = o.get('pointSpread', {})
                                 odds_data['spread_home_open'] = ps.get('home', {}).get('open', {}).get('line', 'N/A')
                                 odds_data['spread_home_current'] = ps.get('home', {}).get('close', {}).get('line', 'N/A')
                                 
                                 # MONEYLINE
                                 # home/away inside moneyline
                                 ml = o.get('moneyline', {})
                                 odds_data['ml_home_open'] = ml.get('home', {}).get('open', {}).get('odds', 'N/A')
                                 odds_data['ml_home_current'] = ml.get('home', {}).get('close', {}).get('odds', 'N/A')
                                 odds_data['ml_visitor_open'] = ml.get('away', {}).get('open', {}).get('odds', 'N/A')
                                 odds_data['ml_visitor_current'] = ml.get('away', {}).get('close', {}).get('odds', 'N/A')
                                 
                                 # TOTAL
                                 tot = o.get('total', {})
                                 odds_data['total_open'] = tot.get('over', {}).get('open', {}).get('line', 'N/A')
                                 odds_data['total_current'] = tot.get('over', {}).get('close', {}).get('line', 'N/A')
                         except Exception:
                             pass

                         active_games.append({
                             "game_id": game_id,
                             "home": home['team']['abbreviation'],
                             "visitor": visitor['team']['abbreviation'],
                             "home_name": home['team'].get('displayName', home['team']['abbreviation']),
                             "visitor_name": visitor['team'].get('displayName', visitor['team']['abbreviation']),
                             "home_logo": home['team'].get('logo', ''),
                             "visitor_logo": visitor['team'].get('logo', ''),
                             "time": ev['status']['type']['shortDetail'], # "7:00 PM"
                             "date": display_date,
                             "home_id": int(home['team']['id']),
                             "visitor_id": int(visitor['team']['id']),
                             "odds": odds_data,
                             "last_updated": datetime.now().strftime("%I:%M %p")
                         })
            except Exception as e:
                print(f"ESPN Schedule Error ({date_str}): {e}")
                continue
                
        return active_games

    def get_team_roster(self, team_id: int) -> List[Dict]:
        """
        Fetches active roster from ESPN.
        Filters out 'Injured' or 'Out' players if status is available.
        """
        roster = []
        try:
            # ESPN Team ID is just the int
            url = f"{self.base_url}/teams/{team_id}/roster"
            r = requests.get(url, timeout=5)
            data = r.json()
            
            athletes = data.get('athletes', [])
            for p in athletes:
                # Filter inactive?
                # p['status']['type'] == 'active'
                if p.get('status', {}).get('type') == 'active':
                    roster.append({
                        "id": int(p['id']),
                        "name": p['fullName'],
                        "number": p.get('jersey', '0')
                    })
        except Exception as e:
            print(f"ESPN Roster Error {team_id}: {e}")
            # Fallback? No, just return empty, let the analyzer handle it.
        return roster

    def get_player_gamelog(self, player_id: int) -> pd.DataFrame:
        """
        Fetches 'Last 5 Games' or Season log from ESPN.
        """
        try:
            # Web API for gamelog
            url = f"{self.web_url}/athletes/{player_id}/gamelog"
            r = requests.get(url, timeout=5)
            data = r.json()
            
            # Parse
            # seasonTypes -> [0] (Regular Season) -> categories -> [0] -> events
            # We need to find the Regular Season structure
            log_entries = []
            
            # Fetch last 3 seasons (Current 2026, plus 2025, 2024)
            seasons = [2026, 2025, 2024]
            
            for yr in seasons:
                try:
                    url = f"{self.web_url}/athletes/{player_id}/gamelog?season={yr}"
                    r = requests.get(url, timeout=3) # Low timeout to be fast
                    data = r.json()
                    
                    season_types = data.get('seasonTypes', [])
                    for st in season_types:
                        # typically st['name'] == "Regular Season"
                        cats = st.get('categories', [])
                        for cat in cats:
                            events = cat.get('events', [])
                            for ev in events:
                                stats = ev.get('stats', [])
                                if not stats: continue
                                
                                try:
                                    # Heuristic: Last element is usually PTS. 
                                    # Safest is to check labels, but this worked for MVP
                                    points = float(stats[-1])
                                    
                                    # Valid Date/Opponent might be missing in some views
                                    game_info = ev.get('game', {})
                                    game_date = game_info.get('date', '2026-01-01T00:00Z')
                                    
                                    opp_info = ev.get('opponent', {})
                                    opp_text = opp_info.get('abbreviation', 'UNK')
                                    opp_id = opp_info.get('id', '0')
                                    
                                    log_entries.append({
                                        'Date': game_date[:10],
                                        'Opponent': opp_text,
                                        'OpponentID': opp_id,
                                        'Season': yr,
                                        'PTS': int(points)
                                    })
                                except Exception:
                                    continue
                except Exception as e:
                    print(f"Season {yr} missing for {player_id}: {e}")
                    continue

            if not log_entries:
                print(f"No log entries found for {player_id}")

            if log_entries:
                df = pd.DataFrame(log_entries)
                # Sort by date descending (Newest first) for display/processing
                df['Date'] = pd.to_datetime(df['Date'])
                
                # IMPORTANT: If dates are missing (default 2026-01-01), sorting scrambles the order.
                # The API returns data in order, so we trust it. 
                # We only sort if we have valid dates.
                
                # Check if all dates are the default
                unique_dates = df['Date'].unique()
                if len(unique_dates) > 1:
                     df = df.sort_values('Date', ascending=False)
                # else: keep API order (which is usually correct)
                return df
                
        except Exception as e:
            print(f"ESPN Gamelog Error {player_id}: {e}")
            
        return pd.DataFrame()

    def get_team_stats(self, team_id: int, season: int) -> Dict[str, float]:
        """
        Fetches 'Pace' and '3P Activity' for a team in a given season.
        Uses offensive stats as a proxy for the 'Game Environment' they create.
        
        Pace = FGA + 0.44*FTA - ORB + TOV (Using per-game averages)
        3P = avgThreePointFieldGoalsMade
        """
        stats = {"pace": 100.0, "3p": 12.0} # Fallbacks
        
        try:
            url = f"{self.base_url}/teams/{team_id}/statistics?season={season}"
            r = requests.get(url, timeout=3)
            if r.status_code != 200:
                return stats
                
            data = r.json()
            cats = data.get('results', {}).get('stats', {}).get('categories', [])
            
            off_stats = {}
            for c in cats:
                if c['name'] == 'offensive':
                    for s in c.get('stats', []):
                        off_stats[s['name']] = float(s.get('value', 0))
            
            if off_stats:
                # Calculate Pace
                fga = off_stats.get('avgFieldGoalsAttempted', 0)
                fta = off_stats.get('avgFreeThrowsAttempted', 0)
                orb = off_stats.get('avgOffensiveRebounds', 0)
                tov = off_stats.get('avgTurnovers', 0)
                
                # Possessions per game
                pace = fga + 0.44 * fta - orb + tov
                
                # 3P Activity
                threes = off_stats.get('avgThreePointFieldGoalsMade', 0)
                
                stats['pace'] = round(pace, 1)
                stats['3p'] = round(threes, 1)
                
        except Exception as e:
            print(f"Team Stats Error {team_id}/{season}: {e}")
            
        return stats

    def _ensure_player_index(self):
        """
        Ensures the local player index exists. If not, builds it.
        """
        if hasattr(self, 'player_index') and self.player_index:
            return

        # Try to load from file
        try:
            import json
            import os
            index_path = "src/data/player_index.json"
            if os.path.exists(index_path):
                with open(index_path, 'r') as f:
                    self.player_index = json.load(f)
                    # print(f"Loaded {len(self.player_index)} players from index.")
                    return
        except Exception as e:
            print(f"Error loading player index: {e}")

        # If not loaded, build it
        self._build_player_index()

    def _build_player_index(self):
        """
        Fetches all teams, then all rosters, to build a master player list.
        """
        self.player_index = []
        teams = self._get_all_teams()
        
        count = 0
        import time
        for team in teams:
            # print(f"Indexing {team['name']}...")
            roster = self.get_team_roster(team['id'])
            for p in roster:
                # Add team info to player
                p['team_id'] = team['id']
                p['team_name'] = team['name']
                p['team_abbr'] = team['abbr']
                self.player_index.append(p)
            count += 1
            # tiny sleep to be nice
            # time.sleep(0.1) 
            
        # Save to file
        try:
            import json
            import os
            os.makedirs("src/data", exist_ok=True)
            with open("src/data/player_index.json", 'w') as f:
                json.dump(self.player_index, f)
            print(f"Player Index Built: {len(self.player_index)} players.")
        except Exception as e:
            print(f"Error saving player index: {e}")

    def _get_all_teams(self):
        """
        Helper to get list of all NBA teams IDs.
        """
        url = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/teams"
        teams = []
        try:
            r = requests.get(url, timeout=5)
            data = r.json()
            for sport in data.get('sports', []):
                for league in sport.get('leagues', []):
                    for team_entry in league.get('teams', []):
                        team = team_entry.get('team', {})
                        teams.append({
                            'id': int(team.get('id')),
                            'name': team.get('displayName'),
                            'abbr': team.get('abbreviation')
                        })
        except Exception as e:
            print(f"Error getting all teams: {e}")
        return teams

    def search_players(self, query: str) -> List[Dict]:
        """
        Searches the local player index for the query string.
        """
        self._ensure_player_index()
        
        query = query.lower().strip()
        results = []
        
        for p in self.player_index:
            if query in p['name'].lower():
                results.append({
                    "id": p['id'], # ESPN ID
                    "name": p['name'],
                    "team": p.get('team_abbr', 'UNK'),
                    "position": p.get('position', ''), # If we had it
                    "number": p.get('number', '')
                })
        
        return results[:10] # Limit results
