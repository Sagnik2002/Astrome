#!/usr/bin/env python3
"""
Simple test script to verify the Hogwarts Leaderboard API is working correctly.
"""

import requests
import json
import uuid
from datetime import datetime, timezone

API_BASE_URL = "http://localhost:8000"

def test_api():
    print("🧪 Testing Hogwarts Leaderboard API")
    print("=" * 50)
    
    # Test 1: Check if API is running
    print("1. Testing API connection...")
    try:
        response = requests.get(f"{API_BASE_URL}/")
        if response.status_code == 200:
            print("   ✅ API is running")
        else:
            print(f"   ❌ API returned status {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Cannot connect to API: {e}")
        return False
    
    # Test 2: Get initial leaderboard
    print("2. Testing leaderboard endpoint...")
    try:
        response = requests.get(f"{API_BASE_URL}/api/leaderboard")
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Leaderboard retrieved: {len(data['leaderboard'])} houses")
        else:
            print(f"   ❌ Leaderboard request failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Leaderboard test failed: {e}")
        return False
    
    # Test 3: Create test events
    print("3. Testing event creation...")
    test_events = [
        {"id": str(uuid.uuid4()), "category": "Gryff", "points": 50, "timestamp": datetime.now(timezone.utc).isoformat()},
        {"id": str(uuid.uuid4()), "category": "Slyth", "points": 30, "timestamp": datetime.now(timezone.utc).isoformat()},
        {"id": str(uuid.uuid4()), "category": "Raven", "points": 40, "timestamp": datetime.now(timezone.utc).isoformat()},
        {"id": str(uuid.uuid4()), "category": "Huff", "points": 35, "timestamp": datetime.now(timezone.utc).isoformat()},
    ]
    
    for event in test_events:
        try:
            response = requests.post(f"{API_BASE_URL}/api/events", json=event)
            if response.status_code == 200:
                print(f"   ✅ Created event: {event['category']} +{event['points']}")
            else:
                print(f"   ❌ Failed to create event: {response.status_code}")
                return False
        except Exception as e:
            print(f"   ❌ Event creation failed: {e}")
            return False
    
    # Test 4: Verify updated leaderboard
    print("4. Testing updated leaderboard...")
    try:
        response = requests.get(f"{API_BASE_URL}/api/leaderboard")
        if response.status_code == 200:
            data = response.json()
            total_points = sum(house['total_points'] for house in data['leaderboard'])
            print(f"   ✅ Updated leaderboard: {total_points} total points")
            
            # Show current standings
            print("   Current standings:")
            for i, house in enumerate(data['leaderboard'], 1):
                print(f"      {i}. {house['house']}: {house['total_points']} points")
        else:
            print(f"   ❌ Updated leaderboard request failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Updated leaderboard test failed: {e}")
        return False
    
    # Test 5: Test time windows
    print("5. Testing time windows...")
    for window in ["5m", "1h", "all"]:
        try:
            response = requests.get(f"{API_BASE_URL}/api/leaderboard?window={window}")
            if response.status_code == 200:
                data = response.json()
                total_points = sum(house['total_points'] for house in data['leaderboard'])
                print(f"   ✅ Window '{window}': {total_points} total points")
            else:
                print(f"   ❌ Window '{window}' failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"   ❌ Window '{window}' test failed: {e}")
            return False
    
    print("\n🎉 All tests passed! The API is working correctly.")
    print("💡 You can now start the frontend and data client.")
    return True

if __name__ == "__main__":
    test_api()