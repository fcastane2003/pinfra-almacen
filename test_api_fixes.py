#!/usr/bin/env python3
"""Script para testear endpoints después de fix"""

import subprocess
import time
import sys
import json

# Iniciar servidor en background
print("[*] Iniciando servidor Flask...")
server_process = subprocess.Popen(
    [sys.executable, "app.py"],
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True,
)

# Esperar a que inicie
time.sleep(12)

try:
    # Test 1: Verificar que el servidor está disponible
    print("\n[TEST 1] Verificando servidor...")
    import urllib.request

    response = urllib.request.urlopen("http://localhost:5000/health")
    print(f"  ✓ Status: {response.status}")

    # Test 2: Obtener token (login)
    print("\n[TEST 2] Obteniendo token de autenticación...")
    # Para esto necesitamos hacer un request al endpoint de login
    import urllib.request
    import json

    login_data = json.dumps({"username": "admin", "password": "admin123"}).encode(
        "utf-8"
    )
    req = urllib.request.Request(
        "http://localhost:5000/api/auth/login",
        data=login_data,
        headers={"Content-Type": "application/json"},
    )
    response = urllib.request.urlopen(req)
    login_response = json.loads(response.read().decode())
    token = login_response.get("access_token")
    print(f"  ✓ Token obtenido: {token[:20]}...")

    # Test 3: Llamar endpoint de proveedores
    print("\n[TEST 3] GET /api/compras/proveedores...")
    req = urllib.request.Request(
        "http://localhost:5000/api/compras/proveedores",
        headers={"Authorization": f"Bearer {token}"},
    )
    response = urllib.request.urlopen(req)
    prov_data = json.loads(response.read().decode())
    print(f"  ✓ Status: {response.status}")
    print(f"  ✓ Proveedores obtenidos: {len(prov_data.get('data', []))}")
    if prov_data.get("data"):
        print(f"    Primer proveedor: {prov_data['data'][0]['nombre']}")

    # Test 4: Llamar endpoint de órdenes
    print("\n[TEST 4] GET /api/compras/ordenes...")
    req = urllib.request.Request(
        "http://localhost:5000/api/compras/ordenes?page=1&per_page=10",
        headers={"Authorization": f"Bearer {token}"},
    )
    response = urllib.request.urlopen(req)
    ordenes_data = json.loads(response.read().decode())
    print(f"  ✓ Status: {response.status}")
    print(f"  ✓ Órdenes obtenidas: {len(ordenes_data.get('data', []))}")

    print("\n✅ TODOS LOS TESTS PASARON")

except Exception as e:
    print(f"\n❌ ERROR: {e}")
    import traceback

    traceback.print_exc()
finally:
    # Terminar servidor
    print("\n[*] Deteniendo servidor...")
    server_process.terminate()
    server_process.wait()
