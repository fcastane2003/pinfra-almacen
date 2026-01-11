import requests
import json

# Token de ejemplo (desde login)
# Primero necesito logearme
login_response = requests.post(
    "http://localhost:5000/api/auth/login",
    json={"username": "admin", "password": "admin123"},
)

if login_response.status_code != 200:
    print(f"Error en login: {login_response.text}")
    exit(1)

token = login_response.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}

# Probar con producto 3 (que tiene 40 unidades según BD)
print("\n=== PRODUCTO 3 ===")
response = requests.get(
    "http://localhost:5000/api/inventario/trazabilidad/resumen/3", headers=headers
)
print(f"Status: {response.status_code}")
data = response.json()
print(f"Stock actual: {data.get('stock_actual')}")
print(f"Total entrada: {data.get('total_entrada')}")
print(f"Total salida: {data.get('total_salida')}")
print(f"Lotes disponibles: {len(data.get('lotes_disponibles', []))}")

# Probar con producto 8 (que tiene 2000 unidades según BD)
print("\n=== PRODUCTO 8 ===")
response = requests.get(
    "http://localhost:5000/api/inventario/trazabilidad/resumen/8", headers=headers
)
print(f"Status: {response.status_code}")
data = response.json()
print(f"Stock actual: {data.get('stock_actual')}")
print(f"Total entrada: {data.get('total_entrada')}")
print(f"Total salida: {data.get('total_salida')}")
print(f"Lotes disponibles: {len(data.get('lotes_disponibles', []))}")

# Probar con producto 29 (que tiene 48 unidades según BD)
print("\n=== PRODUCTO 29 ===")
response = requests.get(
    "http://localhost:5000/api/inventario/trazabilidad/resumen/29", headers=headers
)
print(f"Status: {response.status_code}")
data = response.json()
print(f"Stock actual: {data.get('stock_actual')}")
print(f"Total entrada: {data.get('total_entrada')}")
print(f"Total salida: {data.get('total_salida')}")
print(f"Lotes disponibles: {len(data.get('lotes_disponibles', []))}")
