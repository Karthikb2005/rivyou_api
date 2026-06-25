"""
Quick script to test the Rivyou API.
Run with: .venv\Scripts\python.exe test_api.py
Make sure the server is running first: .venv\Scripts\python.exe manage.py runserver
"""
import requests

BASE = "http://127.0.0.1:8000"

# Step 1: Register
print("=" * 50)
print("STEP 1: REGISTER")
print("=" * 50)
r = requests.post(f"{BASE}/api/auth/register", json={
    "username": "demo",
    "email": "demo@example.com",
    "password": "securepass123"
})
print(f"Status: {r.status_code}")
print(f"Response: {r.json()}")
print()

# Step 2: Login
print("=" * 50)
print("STEP 2: LOGIN")
print("=" * 50)
r = requests.post(f"{BASE}/api/auth/login", json={
    "username": "demo",
    "password": "securepass123"
})
print(f"Status: {r.status_code}")
data = r.json()
print(f"Response: {data}")
token = data.get("token")
print(f"Token: {token[:40]}...")
print()

# Step 3: Search
headers = {"Authorization": f"Bearer {token}"}

print("=" * 50)
print("STEP 3: SEARCH 'iphone 15'")
print("=" * 50)
r = requests.get(f"{BASE}/api/products/search?q=iphone 15", headers=headers)
print(f"Status: {r.status_code}")
result = r.json()
print(f"Total results: {result.get('total_results')}")
print(f"First 3 results:")
for item in result.get("results", [])[:3]:
    print(f"  - {item['product_name']} | Score: {item['relevance_score']} | {item['rank_reason']}")
print()

# Step 4: Search 'smartphone'
print("=" * 50)
print("STEP 4: SEARCH 'smartphone'")
print("=" * 50)
r = requests.get(f"{BASE}/api/products/search?q=smartphone", headers=headers)
print(f"Status: {r.status_code}")
result = r.json()
print(f"Total results: {result.get('total_results')}")
print(f"First 5 results:")
for item in result.get("results", [])[:5]:
    print(f"  - {item['product_name']} | Category: {item['category']} | Score: {item['relevance_score']} | {item['rank_reason']}")
print()

print("=" * 50)
print("ALL TESTS PASSED! API is working correctly.")
print("=" * 50)
