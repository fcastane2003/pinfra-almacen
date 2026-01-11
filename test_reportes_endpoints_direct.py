#!/usr/bin/env python
# -*- coding: utf-8 -*-
import requests
import json

BASE_URL = "http://127.0.0.1:5000"

# Token dummy para prueba
headers = {"Authorization": "Bearer test_token"}

endpoints = [
    "/api/reportes/balance-financiero",
]

print("=" * 70)
print("PRUEBA DE ENDPOINTS DE REPORTES")
print(f"URL Base: {BASE_URL}")
print("=" * 70)

for endpoint in endpoints:
    full_url = f"{BASE_URL}{endpoint}"
    print(f"\nProbando: {full_url}")
    print("-" * 70)
    try:
        response = requests.get(full_url, headers=headers, timeout=10)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text[:1000]}")
    except Exception as e:
        print(f"Exception: {str(e)}")

print("\n" + "=" * 70)
