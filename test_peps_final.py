import requests
import jwt
import json
from datetime import datetime, timedelta

# Clave JWT correcta del archivo config.py
JWT_SECRET = "jwt-almacen-pinfra-2024"

# Crear payload JWT con user_id como string
payload = {
    "exp": datetime.utcnow() + timedelta(hours=1),
    "iat": datetime.utcnow(),
    "sub": "1",  # user_id como string
}

# Generar token
token = jwt.encode(payload, JWT_SECRET, algorithm="HS256")

print(f"Generated JWT Token: {token}")
print(f"Secret Key Used: {JWT_SECRET}")
print(f"User ID: 1 (as string in payload)\n")

# Headers con token JWT
headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

# Realizar request al endpoint PEPS/FIFO
url = "http://127.0.0.1:5000/api/reportes/analisis-peps-fifo"

try:
    response = requests.get(url, headers=headers, timeout=10)
    print(f"Status Code: {response.status_code}")

    if response.status_code == 200:
        data = response.json()
        print("✅ SUCCESS - Endpoint responded with 200 OK")
        print(f"\nResponse Summary:")
        if isinstance(data, dict):
            print(f"  - success: {data.get('success')}")
            print(f"  - message: {data.get('message')}")
            if "data" in data and isinstance(data["data"], dict):
                print(f"  - data keys: {list(data['data'].keys())}")
                if "resumen" in data["data"]:
                    print(f"\n  RESUMEN (Summary):")
                    for key, val in data["data"]["resumen"].items():
                        print(f"    - {key}: {val}")
        print(f"\n\nFull response (first 2000 chars):")
        print(json.dumps(data, indent=2, default=str)[:2000])
    else:
        print(f"❌ Status Code: {response.status_code}")
        print(f"Response: {response.text}")

except requests.exceptions.ConnectionError:
    print("❌ ERROR: Could not connect to server. Is Flask running?")
    print("Run: python app.py")
except Exception as e:
    print(f"❌ ERROR: {type(e).__name__}: {str(e)}")
