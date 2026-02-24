#!/usr/bin/env python3
"""
Quick test to check API response structure
"""
import json
import requests
from datetime import datetime

# First, get auth token
headers = {"Content-Type": "application/json"}

# Login
login_data = {"username": "cesar_carpio", "password": "Password123!"}

print("Step 1: Logging in...")
try:
    response = requests.post(
        "http://localhost:5000/api/auth/login", json=login_data, timeout=5
    )
    if response.status_code == 200:
        data = response.json()
        token = data.get("access_token")
        print(f"✓ Got token: {token[:30]}...")

        # Now test the permisos endpoint
        print("\nStep 2: Calling permisos endpoint...")
        headers["Authorization"] = f"Bearer {token}"
        permisos_response = requests.get(
            "http://localhost:5000/api/permisos/permisos-usuario-actual",
            headers=headers,
            timeout=5,
        )

        if permisos_response.status_code == 200:
            permisos_data = permisos_response.json()
            print(f"✓ Response received:")
            print(f"  Keys in response: {list(permisos_data.keys())}")
            print(f"\n  Full response (first 2000 chars):")
            print(json.dumps(permisos_data, indent=2)[:2000])
        else:
            print(f"✗ Failed: {permisos_response.status_code}")
            print(permisos_response.text)
    else:
        print(f"✗ Login failed: {response.status_code}")
        print(response.text)
except Exception as e:
    print(f"✗ Error: {e}")
    print("Is the server running? Try 'python app.py' in terminal")
