#!/usr/bin/env python
import requests
import json

BASE_URL = "http://127.0.0.1:5000"

# Test login con credentials válidas
print("Intentando login con patricia.patricia...")

response = requests.post(
    f"{BASE_URL}/api/auth/login",
    json={"username": "patricia.patricia", "password": "PPatricia123"},
    timeout=5,
)

print(f"Status Code: {response.status_code}")
print(f"Response Headers: {dict(response.headers)}")
print(f"Response Body:\n{json.dumps(response.json(), indent=2)}")

# Si el login fue exitoso
if response.status_code == 200:
    data = response.json()
    print(f"\nLogin exitoso!")
    print(f"Token: {data['access_token'][:30]}...")
    print(f"Usuario: {data['usuario']}")
else:
    print(f"\nError en login")
