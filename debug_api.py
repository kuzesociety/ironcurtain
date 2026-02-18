import requests
from src.config import ODDS_API_KEY

def test_api():
    print(f"Testing API Key: {ODDS_API_KEY[:4]}...{ODDS_API_KEY[-4:]}")
    
    # 1. Check Usage / Sports
    url = f"https://api.the-odds-api.com/v4/sports/?apiKey={ODDS_API_KEY}"
    try:
        res = requests.get(url)
        print(f"Sports Status: {res.status_code}")
        if res.status_code == 200:
            print("Usage Headers:", {k:v for k,v in res.headers.items() if 'requests' in k})
        else:
            print("Error:", res.text)
            return
            
    except Exception as e:
        print(f"Connection Failed: {e}")
        return

    # 2. Check NBA Events
    sport_key = 'basketball_nba'
    events_url = f"https://api.the-odds-api.com/v4/sports/{sport_key}/events?apiKey={ODDS_API_KEY}"
    events = []
    try:
        res = requests.get(events_url)
        if res.status_code == 200:
            events = res.json()
            print(f"Found {len(events)} active NBA events.")
        else:
            print(f"Events Error: {res.text}")
            return
    except Exception as e:
        print(f"Events Connection Failed: {e}")
        return
        
    if not events:
        print("No events found. Can't test props.")
        return

    # 3. Check Player Props for first event
    event_id = events[0]['id']
    print(f"Testing Props for Event: {events[0]['home_team']} vs {events[0]['away_team']} (ID: {event_id})")
    
    markets = 'player_points'
    props_url = f"https://api.the-odds-api.com/v4/sports/{sport_key}/events/{event_id}/odds?apiKey={ODDS_API_KEY}&regions=us&markets={markets}&oddsFormat=american"
    
    try:
        res = requests.get(props_url)
        if res.status_code == 200:
            data = res.json()
            bookmakers = data.get('bookmakers', [])
            print(f"Found {len(bookmakers)} bookmakers with props.")
            if bookmakers:
                print(f"Sample Bookmaker: {bookmakers[0]['title']}")
                pts_market = next((m for m in bookmakers[0]['markets'] if m['key'] == 'player_points'), None)
                if pts_market:
                    print(f"Sample Prop: {pts_market['outcomes'][0]['name']} {pts_market['outcomes'][0]['point']} ({pts_market['outcomes'][0]['price']})")
                else:
                    print("No player_points market found in bookmaker data.")
        else:
            print(f"Props Error: {res.text}")
    except Exception as e:
        print(f"Props Connection Failed: {e}")

if __name__ == "__main__":
    test_api()
