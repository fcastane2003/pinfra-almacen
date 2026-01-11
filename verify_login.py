#!/usr/bin/env python3
"""Script para verificar login en el sistema"""

import json
import requests
from requests.auth import HTTPBasicAuth
import time
import subprocess
import sys

# Esperar a que el servidor esté listo
print("[*] Iniciando servidor Flask...")
server_process = subprocess.Popen(
    [sys.executable, "app.py"], stdout=subprocess.PIPE, stderr=subprocess.PIPE
)

# Esperar a que inicie
time.sleep(6)

base_url = "http://localhost:5000"

try:
    # Verificar que el servidor está disponible
    print("\n[*] Verificando disponibilidad del servidor...")
    response = requests.get(f"{base_url}/health", timeout=5)
    print(f"    Status: {response.status_code}")
    if response.status_code == 200:
        print("    ✅ Servidor disponible")

    # Intentar login con usuario administrador
    print("\n[*] Intentando login con usuario 'Administrador'...")

    # Primero, obtener los datos del usuario administrador
    response = requests.get(f"{base_url}/api/usuarios?search=Administrador", timeout=5)
    print(f"    Status: {response.status_code}")

    if response.status_code == 200:
        usuarios = response.json()
        print(f"    Usuarios encontrados: {len(usuarios)}")
        if usuarios:
            print(
                f"    Usuario: {usuarios[0]['nombre']}, Username: {usuarios[0]['username']}"
            )

    # Intenta login con usuario 'admin' y contraseña estándar
    print("\n[*] Intentando login con credentials...")
    login_response = requests.post(
        f"{base_url}/api/auth/login",
        json={"username": "admin", "password": "admin123"},
        timeout=5,
    )
    print(f"    Status: {login_response.status_code}")
    print(f"    Response: {login_response.text[:200]}")

    # Verificar requisiciones (sin autenticación, solo para ver si existen)
    print("\n[*] Verificando acceso a requisiciones...")
    response = requests.get(f"{base_url}/api/requisiciones", timeout=5)
    print(f"    Status: {response.status_code}")
    if response.status_code == 200:
        print(f"    ✅ Acceso a requisiciones disponible")
    elif response.status_code == 401:
        print(f"    ⚠️  Se requiere autenticación (esperado)")

    print("\n✅ VERIFICACIÓN COMPLETADA")

except requests.exceptions.ConnectionError:
    print("    ❌ No se puede conectar con el servidor")
    sys.exit(1)
except Exception as e:
    print(f"    ❌ Error: {e}")
    sys.exit(1)
finally:
    # Terminar el servidor
    print("\n[*] Deteniendo servidor...")
    server_process.terminate()
    server_process.wait()
