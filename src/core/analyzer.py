from src.data.live import LiveDataManager
from src.data.market import MarketDataService
from src.core.engine import get_transition_data, calculate_tier
from src.core.kernel import apply_contextual_kernel
import pandas as pd
import numpy as np
import statistics

class GameAnalyzer:
    def __init__(self):
        self.data_manager = LiveDataManager()
        self.market_service = MarketDataService()
        self.team_stats_cache = {}

    def _get_cached_team_stats(self, team_id: int, season: int) -> dict:
        key = f"{team_id}_{season}"
        if key not in self.team_stats_cache:
            self.team_stats_cache[key] = self.data_manager.get_team_stats(team_id, season)
        return self.team_stats_cache[key]

    def analyze_game(self, game_id: str, home_id: int, visitor_id: int):
        """
        Performs full audit on both teams.
        """
        report = {
            "game_id": game_id,
            "home_team": {"id": home_id, "players": [], "total_projected": 0},
            "visitor_team": {"id": visitor_id, "players": [], "total_projected": 0},
            "top_plays": [],
            "prediction": {}
        }
        
        # Fetch Game Metadata (for API matching)
        game_meta = {}
        try:
            today_games = self.data_manager.get_todays_games()
            match = next((g for g in today_games if g['game_id'] == game_id), None)
            if match:
                game_meta = {
                    "home_team": match.get('home_name'),
                    "visitor_team": match.get('visitor_name'),
                    "date": match.get('date')
                }
        except Exception as e:
            print(f"Metadata Fetch Error: {e}")

        # Analyze Home Team (Opponent is Visitor)
        report["home_team"] = self._analyze_team(home_id, visitor_id, game_meta)
        # Analyze Visitor Team (Opponent is Home)
        report["visitor_team"] = self._analyze_team(visitor_id, home_id, game_meta)
        
        # Team Prediction
        home_proj = report["home_team"]["total_projected"]
        vis_proj = report["visitor_team"]["total_projected"]
        
        predicted_winner = "Home" if home_proj > vis_proj else "Visitor"
        margin = abs(home_proj - vis_proj)
        
        report["prediction"] = {
            "winner": predicted_winner,
            "margin": round(margin, 1),
            "home_score": round(home_proj, 1),
            "visitor_score": round(vis_proj, 1)
        }
        
        # Collect Top Plays
        all_players = report["home_team"]["players"] + report["visitor_team"]["players"]
        # Sort by Abs Edge descending
        sorted_plays = sorted(all_players, key=lambda x: abs(x['edge']), reverse=True)
        report["top_plays"] = sorted_plays[:5] # Top 5
        
        return report

    def _analyze_team(self, team_id: int, opponent_id: int, game_meta: dict = None):
        roster = self.data_manager.get_team_roster(team_id)
        team_data = {
            "id": team_id,
            "players": [],
            "total_projected": 0.0
        }
        
        total_proj = 0.0
        
        # Fetch Upcoming Context (Opponent's Stats)
        upcoming_context_stats = self._get_cached_team_stats(opponent_id, 2026)
        
        # PROBABLE LINEUP FILTER
        # 1. Fetch gamelogs for ALL players (or top 12).
        # 2. Calculate "Recent Average Minutes" (Last 5 games).
        # 3. If Mintues < 15, Skip (Bench Warmer / Garbage Time).
        
        analyzed_count = 0
        
        print(f"Analyzing Team {team_id} with {len(roster)} players...")

        for player in roster:
            try:
                # 1. Analyze Player
                player_result = self._analyze_player(player, upcoming_context_stats, game_meta=game_meta)
                
                if player_result is None:
                    continue

                team_data["players"].append(player_result)
                analyzed_count += 1
                
            except ValueError as ve:
                print(f"Skipping {player['name']}: {ve}")
                continue
            except Exception as e:
                print(f"Skipping {player['name']}: {e}")
                continue
                
        # Roster Normalization Protocol (8-Slot Fixed)
        team_data["total_projected"] = self._calculate_normalized_score(team_data["players"])
        
        return team_data

    def _calculate_normalized_score(self, players: list) -> float:
        """
        Applies Roster Normalization Protocol:
        1. Partition into Market-Backed (M) and Estimates (E).
        2. If |M| >= 8, use top 8 Market players.
        3. If |M| < 8:
           - Take all k Market players.
           - Fill N = (8 - k) slots with Median(E).
        """
        if not players:
            return 0.0
            
        # Partition
        market_backed = [p for p in players if not p.get('is_estimated', False)]
        estimates = [p for p in players if p.get('is_estimated', False)]
        
        k = len(market_backed)
        target_slots = 8
        
        final_score = 0.0
        
        if k >= target_slots:
            # Case 1: We have enough real data. Take top 8 by projection.
            # (Or maybe top 8 by market line? Usually projection is the "score" we care about)
            # Let's sort by projection descending.
            top_m = sorted(market_backed, key=lambda x: x['projection'], reverse=True)[:target_slots]
            final_score = sum(p['projection'] for p in top_m)
            print(f"Normalization: Using Top {target_slots} Market Players (k={k})")
        else:
            # Case 2: Mix of Market + Median Fill
            n_needed = target_slots - k
            
            # Sum of all market players
            market_sum = sum(p['projection'] for p in market_backed)
            
            # Calculate Median of Estimates
            if estimates:
                est_projections = [p['projection'] for p in estimates]
                median_e = statistics.median(est_projections)
            else:
                # Fallback if no estimates at all (unlikely if k < 8, but possible with small rosters)
                # Use min of market? or 0? 
                # Let's use min of market or 0.
                if market_backed:
                    median_e = min(p['projection'] for p in market_backed)
                else:
                    median_e = 0.0
            
            fill_value = median_e * n_needed
            final_score = market_sum + fill_value
            
            print(f"Normalization: k={k} Market, N={n_needed} Fill. Median(E)={median_e:.1f}. Fill={fill_value:.1f}")
            
        return round(final_score, 1)

    def _analyze_player(self, player: dict, upcoming_context_stats: dict, backtrack: int = 0, game_meta: dict = None) -> dict:
        """
        Analyzes a single player. Supports backtracking (ignoring last N games).
        Returns None if player should be skipped.
        """
        # 1. Get Gamelog
        df = self.data_manager.get_player_gamelog(player['id'])
        if df.empty:
            # print(f"Skipping {player['name']} (Empty Gamelog)")
            raise ValueError(f"Skipping {player['name']} (Empty Gamelog)")
            
        # 2. Backtrack Logic
        actual_score = None
        
        if backtrack > 0:
            if len(df) <= backtrack:
                raise ValueError(f"Insufficient history for backtrack {backtrack}")
            
            target_game_idx = backtrack - 1 # 0-indexed: backtrack=1 means game 0 (most recent)
            if target_game_idx < 0: target_game_idx = 0
            
            # Capture Actual
            target_game = df.iloc[target_game_idx]
            try:
                 # Explicitly cast numpy types to python native
                 raw_pts = target_game['PTS']
                 # print(f"DEBUG REF: {raw_pts} type: {type(raw_pts)}")
                 actual_score = int(float(raw_pts)) 
            except Exception as e:
                 print(f"FAILED TO CAPTURE ACTUAL SCORE: {e}")
                 pass
            
            # Slice DF: Use data strictly AFTER the target game (chronologically previous)
            df = df.iloc[backtrack:] 
            
            # Overwrite context with the historical opponent
            try:
                opp_id = int(target_game.get('OpponentID', 0))
                season = int(target_game.get('Season', 2026))
                upcoming_context_stats = self._get_cached_team_stats(opp_id, season)
            except Exception:
                pass
        
        # 3. Check Role (Minutes/Points)
        season_avg = df['PTS'].mean()
        if season_avg < 1.0: 
            raise ValueError(f"Low Volume (Bench Warmer): {player['name']} averages {season_avg:.1f} PPG (< 1.0)")

        # 4. Get Recent Stats (Input for Transition)
        recent_points = int(df.iloc[0]['PTS']) 

        # 5. Market Line
        # If backtracking, we don't have historical lines. Use Season Avg or a Mock.
        market_line = season_avg 
        market = {} # Default
        if backtrack == 0:
            market = self.market_service.get_player_props(player['name'], season_avg, game_metadata=game_meta)
            market_line = market.get('line', season_avg)
        
        # 6. Iron-Curtain Logic
        engine_result = get_transition_data(df, recent_points)
        next_game_data = engine_result['data']
        clustering_type = engine_result['type']
        
        if not next_game_data:
            raise ValueError(f"No historical matches found for {recent_points} PTS transition")
        
        scores_only = []
        hist_contexts = []
        
        for game in next_game_data:
            scores_only.append(game['score'])
            hist_stats = self._get_cached_team_stats(game['opponent_id'], game['season'])
            hist_contexts.append(hist_stats)

        # Apply Kernel
        curr_context = upcoming_context_stats
        context_median = apply_contextual_kernel(scores_only, hist_contexts, curr_context)
        
        # Result
        edge = context_median - market_line
        tier = calculate_tier(abs(edge), len(scores_only))
        
        try:
            stat_mode = statistics.mode(scores_only)
        except statistics.StatisticsError:
            stat_mode = scores_only[0] 
        
        stat_median = statistics.median(scores_only)
        
        direction = "OVER" if edge > 0 else "UNDER"
        formula = f"{context_median} (Proj) - {market_line} (Line) = {round(edge, 1)}"
        
        # actual_score is already captured at start of function if backtrack > 0

        return {
            "id": player['id'],
            "name": player['name'],
            "recent_points": recent_points,
            "market_line": market_line,
            "projection": round(context_median, 1),
            "edge": round(edge, 1),
            "tier": tier,
            "sample": len(scores_only),
            "stat_mode": stat_mode,
            "stat_median": stat_median,
            "is_estimated": market.get('is_estimated', False),
            "bookmaker": market.get('bookmaker', 'N/A'),
            "odds": market.get('odds', -110),
            "direction": direction,
            "formula": formula,
            "logic_type": clustering_type,
            "backtrack": backtrack,
            "actual_score": actual_score
        }
