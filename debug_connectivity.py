import sys
import time
import requests
import os

print("=== IRON CURTAIN DIAGNOSTIC TOOL ===")
print(f"Python: {sys.version}")

print("\n[1/3] Checking Dependencies...")
try:
    import pandas
    print(f"PASS: pandas {pandas.__version__}")
except ImportError:
    print("FAIL: pandas not installed.")

try:
    import numpy
    print(f"PASS: numpy {numpy.__version__}")
except ImportError:
    print("FAIL: numpy not installed.")

try:
    import fastapi
    print(f"PASS: fastapi {fastapi.__version__}")
except ImportError:
    print("FAIL: fastapi not installed.")

print("\n[2/3] Checking ESPN API Connectivity...")
start = time.time()
try:
    r = requests.get("https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard", timeout=10)
    elapsed = time.time() - start
    if r.status_code == 200:
        print(f"PASS: ESPN Accessible ({elapsed:.2f}s)")
        data = r.json()
        print(f"      Found {len(data.get('events', []))} events.")
    else:
        print(f"FAIL: ESPN Status Code {r.status_code}")
except Exception as e:
    print(f"FAIL: ESPN Connection Error: {e}")

print("\n[3/3] Checking The-Odds-API Connectivity...")
API_KEY = "6e6cbb57727afe1d01edecaa3f5ae066"
start = time.time()
try:
    url = f"https://api.the-odds-api.com/v4/sports/basketball_nba/odds?regions=us&markets=h2h&apiKey={API_KEY}"
    r = requests.get(url, timeout=10)
    elapsed = time.time() - start
    if r.status_code == 200:
        print(f"PASS: The-Odds-API Accessible ({elapsed:.2f}s)")
        print(f"      Remaining Requests: {r.headers.get('x-requests-remaining', 'PnK')}")
    else:
        print(f"FAIL: The-Odds-API Status Code {r.status_code}")
        print(f"      {r.text}")
except Exception as e:
    print(f"FAIL: The-Odds-API Connection Error: {e}")

print("\n=== DIAGNOSTICS COMPLETE ===")
print("Please send a screenshot of this window if any FAILures occurred.")
input("Press Enter to close...")
