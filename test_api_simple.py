#!/usr/bin/env python
import requests
import json

BASE_URL = "http://127.0.0.1:5000"

print("=" * 60)
print("TEST 1: LOGIN COMO AUXILIAR (patricia.patricia)")
print("=" * 60)

login_response = requests.post(
    f"{BASE_URL}/api/auth/login",
    json={"username": "patricia.patricia", "password": "PPatricia123"},
)

print(f"Status: {login_response.status_code}")
data = login_response.json()

if login_response.status_code == 200:
    token = data.get("access_token")
    print(f"[OK] Login exitoso. Token: {token[:20]}...")

    print("\n" + "=" * 60)
    print("TEST 2: GET /api/requisiciones (CON TOKEN)")
    print("=" * 60)

    headers = {"Authorization": f"Bearer {token}"}
    get_response = requests.get(f"{BASE_URL}/api/requisiciones", headers=headers)

    print(f"Status: {get_response.status_code}")
    get_data = get_response.json()
    print(f"Total requisiciones (Auxiliar): {len(get_data.get('data', []))}")

    if get_data.get("data"):
        print("Requisiciones encontradas:")
        for req in get_data["data"][:2]:
            print(f"  - {req.get('numero')}: {req.get('estado')}")
    else:
        print("No hay requisiciones")

    print("\n" + "=" * 60)
    print("TEST 3: POST /api/requisiciones (CREAR)")
    print("=" * 60)

    post_response = requests.post(
        f"{BASE_URL}/api/requisiciones",
        headers=headers,
        json={"descripcion": "Test requisicion", "estado": "Pendiente"},
    )

    print(f"Status: {post_response.status_code}")
    print(f"Response: {json.dumps(post_response.json(), indent=2)[:300]}")

else:
    print(f"[ERROR] Login fallido: {data}")

print("\n" + "=" * 60)
print("TEST 4: LOGIN COMO ADMIN - VER TODAS")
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
    total = len(admin_data.get("data", []))
    print(f"Total requisiciones (Admin): {total}")
    if total > 0:
        print("Primeras 3 requisiciones:")
        for req in admin_data["data"][:3]:
            print(
                f"  - {req.get('numero')}: Usuario {req.get('solicitante_id')}, Estado {req.get('estado')}"
            )
