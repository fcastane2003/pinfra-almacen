#!/usr/bin/env python
"""Test endpoints to verify they work"""
import requests
import json
import time

time.sleep(2)  # Wait for server to start

try:
    # Login
    print("[*] Logging in...")
    r = requests.post(
        "http://localhost:5000/api/auth/login",
        json={"username": "admin", "password": "admin"},
        timeout=5,
    )
    print(f"Login status: {r.status_code}")

    if r.status_code == 200:
        data = r.json()
        if "access_token" in data:
            token = data["access_token"]
            print("[OK] Token obtained")

            # Test endpoint 1: /api/requisiciones/requisiciones
            print("\n[*] Testing /api/requisiciones/requisiciones?page=1&per_page=1")
            r2 = requests.get(
                "http://localhost:5000/api/requisiciones/requisiciones?page=1&per_page=1",
                headers={"Authorization": f"Bearer {token}"},
                timeout=5,
            )
            print(f"Status: {r2.status_code}")
            if r2.status_code == 200:
                resp = r2.json()
                print(f'[OK] SUCCESS! Got {len(resp.get("data", []))} items')
                print(f'   Total items: {resp.get("total", 0)}')
            else:
                print(f"[ERROR] ERROR: {r2.text[:200]}")

            # Test endpoint 2: /api/reportes/movimientos
            print("\n[*] Testing /api/reportes/movimientos?page=1&per_page=1000")
            r3 = requests.get(
                "http://localhost:5000/api/reportes/movimientos?page=1&per_page=1000",
                headers={"Authorization": f"Bearer {token}"},
                timeout=5,
            )
            print(f"Status: {r3.status_code}")
            if r3.status_code == 200:
                resp = r3.json()
                print(f'[OK] SUCCESS! Got {len(resp.get("data", []))} items')
                print(f'   Total items: {resp.get("total", 0)}')
            else:
                print(f"[ERROR] ERROR: {r3.text[:200]}")
        else:
            print("[ERROR] No token in response")
    else:
        print(f"[ERROR] Login failed: {r.text}")
except Exception as e:
    import traceback

    print(f"[ERROR] Error: {type(e).__name__}: {e}")
    traceback.print_exc()
