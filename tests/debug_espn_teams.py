import requests
import json

def get_teams():
    url = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/teams"
    print(f"Fetching Teams from {url}")
    try:
        r = requests.get(url, timeout=5)
        if r.status_code == 200:
            data = r.json()
            teams = []
            # Structure: sports -> [0] -> leagues -> [0] -> teams -> [ {team: {...}} ]
            for sport in data.get('sports', []):
                for league in sport.get('leagues', []):
                    for team_entry in league.get('teams', []):
                        team = team_entry.get('team', {})
                        teams.append({
                            'id': team.get('id'),
                            'name': team.get('displayName'),
                            'abbr': team.get('abbreviation')
                        })
            
            print(f"Found {len(teams)} teams.")
            print(json.dumps(teams[:3], indent=2))
            return teams
        else:
            print(f"Failed to fetch teams. Status: {r.status_code}")
            return []
    except Exception as e:
        print(f"Error: {e}")
        return []

if __name__ == "__main__":
    get_teams()
