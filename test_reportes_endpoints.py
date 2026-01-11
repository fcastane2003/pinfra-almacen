#!/usr/bin/env python
# -*- coding: utf-8 -*-
import requests
import json

BASE_URL = "http://localhost:5000"

# Token dummy para prueba
headers = {"Authorization": "Bearer test_token"}

endpoints = [
    "/api/reportes/balance-financiero",
    "/api/reportes/requisiciones-desglosadas",
    "/api/reportes/kpis-avanzados",
]

print("=" * 70)
print("PRUEBA DE ENDPOINTS DE REPORTES")
print("=" * 70)

for endpoint in endpoints:
    print(f"\nProbando: {endpoint}")
    print("-" * 70)
    try:
        response = requests.get(f"{BASE_URL}{endpoint}", headers=headers, timeout=10)
        print(f"Status Code: {response.status_code}")

        if response.status_code == 200:
            data = response.json()
            print(
                f"Response: {json.dumps(data, indent=2, ensure_ascii=False)[:500]}..."
            )
        else:
            print(f"Error: {response.text[:300]}")
    except Exception as e:
        print(f"Exception: {str(e)}")

print("\n" + "=" * 70)
