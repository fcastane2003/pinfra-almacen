#!/usr/bin/env python
import requests
import json

BASE_URL = "http://127.0.0.1:5000"

# Test 1: Login como Auxiliar (patricia.patricia)
print("=" * 60)
print("TEST 1: LOGIN COMO AUXILIAR (patricia.patricia)")
print("=" * 60)

login_response = requests.post(
    f"{BASE_URL}/api/auth/login",
    json={"username": "patricia.patricia", "password": "PPatricia123"},
)

print(f"Status: {login_response.status_code}")
data = login_response.json()
print(f"Response: {json.dumps(data, indent=2)}")

if login_response.status_code == 200:
    token = data.get("access_token")
    print(f"\n✅ Login exitoso. Token: {token[:20]}...")

    # Test 2: GET requisiciones con token
    print("\n" + "=" * 60)
    print("TEST 2: GET /api/requisiciones (CON TOKEN)")
    print("=" * 60)

    headers = {"Authorization": f"Bearer {token}"}
    get_response = requests.get(f"{BASE_URL}/api/requisiciones", headers=headers)

    print(f"Status: {get_response.status_code}")
    get_data = get_response.json()
    print(f"Response: {json.dumps(get_data, indent=2)}")

    # Test 3: POST crear nueva requisicion
    print("\n" + "=" * 60)
    print("TEST 3: POST /api/requisiciones (CREAR)")
    print("=" * 60)

    post_data = {
        "numero": "REQ-MANUAL-001",
        "descripcion": "Requisición manual de prueba",
        "estado": "Pendiente",
    }

    post_response = requests.post(
        f"{BASE_URL}/api/requisiciones", headers=headers, json=post_data
    )

    print(f"Status: {post_response.status_code}")
    print(f"Response: {json.dumps(post_response.json(), indent=2)}")

else:
    print(f"❌ Error en login: {data}")

# Test 4: Login como Admin y verificar que ve todas
print("\n" + "=" * 60)
print("TEST 4: LOGIN COMO ADMIN - VER TODAS LAS REQUISICIONES")
print("=" * 60)

admin_login = requests.post(
    f"{BASE_URL}/api/auth/login", json={"username": "admin", "password": "PakIPf4@T1Hz"}
)

if admin_login.status_code == 200:
    admin_token = admin_login.json().get("access_token")
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    admin_get = requests.get(f"{BASE_URL}/api/requisiciones", headers=admin_headers)

    print(f"Status: {admin_get.status_code}")
    admin_data = admin_get.json()
    print(f"Total requisiciones (Admin): {len(admin_data.get('data', []))}")
    print(f"Response: {json.dumps(admin_data, indent=2)[:500]}...")
