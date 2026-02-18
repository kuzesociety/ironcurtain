import requests

def test_id_compatibility(nba_id, espn_id):
    base_url = "https://site.web.api.espn.com/apis/common/v3/sports/basketball/nba"
    
    # 1. Athlete Endpoint with NBA ID
    url1 = f"{base_url}/athletes/{nba_id}"
    print(f"Testing NBA ID ({nba_id}) on ESPN: {url1}")
    try:
        r = requests.get(url1, timeout=5)
        if r.status_code == 200:
            data = r.json()
            player = data.get('athlete', {})
            print(f"SUCCESS? Name: {player.get('displayName')}, ID: {player.get('id')}")
        else:
            print(f"Failed with NBA ID. Status: {r.status_code}")
    except Exception as e:
        print(f"Error: {e}")

    # 2. Athlete Endpoint with ESPN ID (Control)
    url2 = f"{base_url}/athletes/{espn_id}"
    print(f"Testing ESPN ID ({espn_id}) on ESPN: {url2}")
    try:
        r = requests.get(url2, timeout=5)
        if r.status_code == 200:
            data = r.json()
            player = data.get('athlete', {})
            print(f"SUCCESS (Control). Name: {player.get('displayName')}, ID: {player.get('id')}")
        else:
            print(f"Failed with ESPN ID. Status: {r.status_code}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    # LeBron: NBA 2544, ESPN 1966
    test_id_compatibility("2544", "1966")
