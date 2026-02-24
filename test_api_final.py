import requests
import json

response = requests.get(
    "http://127.0.0.1:5000/api/requisiciones/requisiciones?page=1&per_page=10"
)
data = response.json()

print("RESPUESTA DEL API (primeros 10 registros):")
print("=" * 70)
if "data" in data:
    for req in data["data"]:
        print(f"ID {req['id']:3d} → {req['numero']}")
else:
    print(json.dumps(data, indent=2)[:500])
