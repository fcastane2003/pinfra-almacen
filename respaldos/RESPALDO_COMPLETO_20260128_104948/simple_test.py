#!/usr/bin/env python3
"""
Simple test using requests library
"""
import requests
import json
import time

# Wait for server
time.sleep(1)

try:
    # Login
    login = requests.post(
        "http://localhost:5000/api/auth/login",
        json={"username": "cesar_carpio", "password": "Password123!"},
    )

    token = login.json()["access_token"]

    # Call API
    resp = requests.get(
        "http://localhost:5000/api/permisos/permisos-usuario-actual",
        headers={"Authorization": f"Bearer {token}"},
    )

    data = resp.json()

    # Write to file
    with open("test_response.txt", "w", encoding="utf-8") as f:
        f.write(f"Status: {resp.status_code}\n")
        f.write(f"Keys in response: {list(data.keys())}\n\n")
        f.write(f"First 3000 chars:\n{json.dumps(data, indent=2)[:3000]}\n")

    print("Test complete. See test_response.txt")

except Exception as e:
    with open("test_response.txt", "w") as f:
        f.write(f"ERROR: {str(e)}")
    print(f"Error: {e}")
