#!/usr/bin/env python
import requests
import jwt
from datetime import datetime, timedelta
import json

# Generar token JWT
secret_key = "your-secret-key"  # Verificar esta clave en config.py
payload = {
    "username": "admin",
    "iat": datetime.utcnow(),
    "exp": datetime.utcnow() + timedelta(hours=1),
}
token = jwt.encode(payload, secret_key, algorithm="HS256")

try:
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(
        "http://127.0.0.1:5000/api/reportes/analisis-peps-fifo",
        headers=headers,
        timeout=5,
    )
    print(f"Status: {response.status_code}")

    if response.status_code == 200:
        data = response.json()
        print(f'Exito: {data["success"]}')
        print(f'Productos: {data["resumen"]["productos_analizados"]}')
    elif response.status_code == 401:
        print("Autenticación JWT inválida")
    elif response.status_code == 500:
        print("Error 500 en el servidor")
        print(response.text[:500])
    else:
        print(f"Error {response.status_code}")
        print(response.text[:300])
except Exception as e:
    print(f"Error: {str(e)}")
