#!/usr/bin/env python
import subprocess
import time
import sys

print("▶️  Iniciando aplicación Flask...")
print("=" * 60)

# Iniciar el servidor Flask
proc = subprocess.Popen(
    [sys.executable, "app.py"],
    cwd=r"c:\Users\francisco.castaneda\almacen-pinfra",
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    universal_newlines=True,
    bufsize=1,
)

# Esperar a que el servidor esté listo
print("⏳ Esperando que el servidor se inicie...")
time.sleep(5)

# Probar el login
print("\n🔐 Probando login...")
import requests
import json

try:
    response = requests.post(
        "http://127.0.0.1:5000/api/auth/login",
        json={"username": "admin", "password": "Admin@2026"},
        timeout=5,
    )

    print(f"\n✅ Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print("\n✅ LOGIN EXITOSO")
        print("\nDatos del usuario:")
        for key, value in data.items():
            if key != "access_token":
                print(f"  {key}: {value}")
            else:
                print(f"  access_token: {value[:30]}...")
    else:
        print(f"❌ Error: {response.text}")

except Exception as e:
    print(f"❌ Error: {e}")
finally:
    proc.terminate()
    print("\n⏹️  Servidor detenido")
