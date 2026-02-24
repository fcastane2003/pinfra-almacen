import requests
import jwt
import json
from datetime import datetime, timedelta

# Clave JWT correcta del archivo config.py
JWT_SECRET = "jwt-almacen-pinfra-2024"

# Crear payload JWT
payload = {
    "exp": datetime.utcnow() + timedelta(hours=1),
    "iat": datetime.utcnow(),
    "sub": "test_user",
}

# Generar token
token = jwt.encode(payload, JWT_SECRET, algorithm="HS256")

print(f"Generated JWT Token: {token}")
print(f"Secret Key Used: {JWT_SECRET}\n")

# Headers con token JWT
headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

# Realizar request al endpoint PEPS/FIFO
url = "http://127.0.0.1:5000/api/reportes/analisis-peps-fifo"

try:
    response = requests.get(url, headers=headers, timeout=10)
    print(f"Status Code: {response.status_code}")
    print(f"Response Headers: {dict(response.headers)}\n")

    if response.status_code == 200:
        data = response.json()
        print("✅ SUCCESS - Endpoint responded with 200 OK")
        print(
            f"Response structure: {json.dumps(data, indent=2, default=str)[:1000]}..."
        )
    else:
        print(f"❌ Status Code: {response.status_code}")
        print(f"Response: {response.text[:500]}")

except requests.exceptions.ConnectionError:
    print("❌ ERROR: Could not connect to server. Is Flask running?")
except Exception as e:
    print(f"❌ ERROR: {type(e).__name__}: {str(e)}")
