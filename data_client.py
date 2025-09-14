#!/usr/bin/env python3
"""
Data client that sends house points events to the Hogwarts Leaderboard API.
This replaces the direct database insertion approach with HTTP API calls.
"""

import json
import requests
import time
import sys
from data_gen import record_stream

API_BASE_URL = "http://localhost:8000"

def send_event(event_data):
    """Send a house points event to the API."""
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/events",
            json=event_data,
            timeout=5
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Sent: {event_data['category']} +{event_data['points']} pts")
            return True
        else:
            print(f"❌ Error {response.status_code}: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Connection error - is the backend server running?")
        return False
    except requests.exceptions.Timeout:
        print("❌ Request timeout")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

def main():
    print("🏰 Hogwarts House Points Data Client")
    print("Sending house points events to the leaderboard API...")
    print("Press Ctrl+C to stop\n")
    
    try:
        # Test API connection first
        response = requests.get(f"{API_BASE_URL}/", timeout=5)
        if response.status_code != 200:
            print("❌ API server not responding correctly")
            sys.exit(1)
            
        print("✅ Connected to API server")
        print("-" * 50)
        
        # Start sending events
        for record in record_stream(delay_range=(1, 3)):
            success = send_event(record)
            if not success:
                print("Retrying in 5 seconds...")
                time.sleep(5)
                
    except KeyboardInterrupt:
        print("\n\n🛑 Stopped by user")
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to API server. Make sure it's running on http://localhost:8000")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()