import requests
import json

def test_search(query):
    print(f"--- Testing Search for '{query}' ---")

    # Limit 5
    # Type player
    # Sport basketball
    # League nba
    
    # Endpoint 1: Common V3 (mentioned in comments)
    url1 = f"http://site.api.espn.com/apis/common/v3/search?region=us&lang=en&q={query}&limit=5&type=player&sport=basketball&league=nba"
    print(f"Testing URL 1: {url1}")
    try:
        r = requests.get(url1, timeout=5)
        if r.status_code == 200:
            data = r.json()
            print(f"URL 1 Status: 200 OK")
            # print(json.dumps(data, indent=2)[:500])
            items = data.get('items', [])
            print(f"URL 1 Items Found: {len(items)}")
            for item in items:
                print(f" - {item.get('displayName')} (ID: {item.get('id')})")
        else:
            print(f"URL 1 Status: {r.status_code}")
    except Exception as e:
        print(f"URL 1 Error: {e}")

    print("\n")

    # Endpoint 2: Search V2 (currently in code)
    url2 = "https://site.api.espn.com/apis/search/v2"
    params = {
        "limit": 5,
        "q": query,
        "type": "player",
        "sport": "basketball",
        "league": "nba"
    }
    print(f"Testing URL 2: {url2} with params {params}")
    try:
        r = requests.get(url2, params=params, timeout=5)
        if r.status_code == 200:
            data = r.json()
            print(f"URL 2 Status: 200 OK")
            if isinstance(data, list):
                 print(f"URL 2 Data is List (Unexpected?): {data[:2]}")
            else:
                results = data.get('results', []) # check structure
                # The code says 'items' but let's check keys
                print(f"URL 2 Keys: {list(data.keys())}")
                
                # Check mapping
                if 'items' in data: # The code assumes 'items'
                     items = data.get('items', [])
                     print(f"URL 2 Items Found: {len(items)}")
                     for item in items:
                        print(f" - {item.get('displayName')} (ID: {item.get('id')})")
                
                if 'results' in data:
                     results = data.get('results', [])
                     print(f"URL 2 Results Found: {len(results)}")
        else:
            print(f"URL 2 Status: {r.status_code}")
    except Exception as e:
        print(f"URL 2 Error: {e}")

if __name__ == "__main__":
    test_search("LeBron")
    test_search("Curry")
