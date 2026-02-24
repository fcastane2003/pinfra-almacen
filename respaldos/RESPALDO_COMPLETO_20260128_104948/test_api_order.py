import requests

# Login
resp_login = requests.post(
    "http://127.0.0.1:5000/api/auth/login",
    json={"username": "admin", "password": "admin123"},
)

if resp_login.status_code == 200:
    token = resp_login.json().get("access_token")
    print(f"[OK] Token obtenido")

    # Get requisiciones
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(
        "http://127.0.0.1:5000/api/requisiciones/requisiciones?page=1&per_page=15",
        headers=headers,
    )

    if resp.status_code == 200:
        data = resp.json()
        print("\nRESULTADO API (primeros 5 IDs):")
        print("=" * 40)
        for i, req in enumerate(data.get("data", [])[:5]):
            id_val = req.get("id")
            numero = req.get("numero_requisicion") or req.get("numero") or "N/A"
            print(f"  [{i+1}] ID {id_val}: {numero}")
            if i == 0:
                print(f"\nCampos: {list(req.keys())[:5]}...")

        print("\n... último ID:")
        last = data.get("data", [])[-1] if data.get("data") else {}
        print(f"  ID {last.get('id'):3d} → {last.get('numero')}")
    else:
        print(f"API Error: {resp.status_code}")
else:
    print(f"Login failed: {resp_login.status_code} - {resp_login.text}")
