import requests
import time

time.sleep(3)

login_data = {"username": "admin", "password": "admin123"}
r = requests.post("http://127.0.0.1:5000/api/auth/login", json=login_data, timeout=5)
token = r.json()["access_token"]

# Acceder a requisiciones
headers = {"Authorization": f"Bearer {token}"}
r2 = requests.get(
    "http://127.0.0.1:5000/api/requisiciones/?page=1&per_page=10", headers=headers
)
print(f"Status: {r2.status_code}")
if r2.status_code == 200:
    data = r2.json()
    print(f"✓ Requisiciones cargadas correctamente")
    print(f'✓ Total: {data.get("total", 0)}')
    if "data" in data and len(data["data"]) > 0:
        print(f"✓ Primeros detalles cargados")
else:
    print(f"✗ ERROR: {r2.text[:300]}")
