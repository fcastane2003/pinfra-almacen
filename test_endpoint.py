import json
import requests

# Obtener la respuesta del API
headers = {
    "Authorization": "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzcWwiOnRydWUsInVzZXJfaWQiOjEsImZyZXNoIjp0cnVlfQ.dGVzdA"
}
response = requests.get(
    "http://localhost:5000/api/inventario/trazabilidad/resumen/65",
    headers=headers,
    timeout=5,
)

if response.status_code == 200:
    data = response.json()
    print("=== RESPUESTA DEL ENDPOINT ===")
    print(json.dumps(data, indent=2, default=str))
else:
    print(f"Error: {response.status_code}")
    print(response.text)
