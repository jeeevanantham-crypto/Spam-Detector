
import requests
import json

BASE_URL = "http://127.0.0.1:5000"

def test_search():
    print("\n[TEST] Searching for 'prize'...")
    try:
        r = requests.get(f"{BASE_URL}/api/search?q=prize")
        print(f"Status: {r.status_code}")
        print(f"Results: {len(r.json().get('data', []))}")
    except Exception as e:
        print(f"Error: {e}")

def test_quarantine():
    print("\n[TEST] Fetching quarantine...")
    try:
        r = requests.get(f"{BASE_URL}/api/quarantine")
        print(f"Status: {r.status_code}")
        print(f"Data: {len(r.json().get('data', []))}")
    except Exception as e:
        print(f"Error: {e}")

def test_stats():
    print("\n[TEST] Fetching advanced stats...")
    try:
        r = requests.get(f"{BASE_URL}/api/stats/advanced")
        print(f"Status: {r.status_code}")
        print(json.dumps(r.json().get('data', {}), indent=2))
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_search()
    test_quarantine()
    test_stats()
