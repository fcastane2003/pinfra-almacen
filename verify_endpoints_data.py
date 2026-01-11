#!/usr/bin/env python
"""
Script para verificar si los endpoints de reportes retornan datos
"""

import requests
import json
import time
import subprocess
import os
import signal

# URLs de endpoints
BASE_URL = "http://localhost:5000"
ENDPOINTS = {
    "lotes-fifo": "/api/reportes/lotes-fifo",
    "movimientos": "/api/reportes/movimientos-detallados",
    "balance": "/api/reportes/balance-financiero",
    "kpis": "/api/reportes/kpis",
}


def kill_python_processes():
    """Detener procesos Python en ejecución"""
    try:
        os.system(
            "Get-Process python -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue"
        )
        time.sleep(2)
    except:
        pass


def start_server():
    """Iniciar servidor Flask"""
    print("🔄 Iniciando servidor...")
    # Ejecutar app.py en background
    os.system("python app.py > server_debug.log 2>&1 &")
    time.sleep(4)  # Esperar a que el servidor inicie


def test_endpoints():
    """Probar endpoints y mostrar respuestas"""

    print("\n" + "=" * 80)
    print("VERIFICANDO ENDPOINTS DE REPORTES")
    print("=" * 80 + "\n")

    # Primero, obtener token de autenticación
    print("🔐 Intentando obtener token de autenticación...")

    try:
        # Intentar login
        login_response = requests.post(
            f"{BASE_URL}/api/auth/login",
            json={"username": "admin", "password": "admin"},
            timeout=5,
        )

        print(f"   Login Status: {login_response.status_code}")

        if login_response.status_code == 200:
            try:
                token = login_response.json().get("access_token")
                print(f"   ✅ Token obtenido")
            except:
                token = None
                print(f"   ❌ No se pudo extraer token")
        else:
            token = None
            print(f"   ❌ Login falló")
            print(f"   Respuesta: {login_response.text[:200]}")

    except Exception as e:
        print(f"   ❌ Error al intentar login: {e}")
        token = None

    # Probar endpoints
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    print("\n" + "-" * 80)
    print("PROBANDO ENDPOINTS (con y sin autenticación):")
    print("-" * 80 + "\n")

    for name, endpoint in ENDPOINTS.items():
        print(f"📍 Endpoint: {endpoint}")

        # Sin autenticación
        try:
            response = requests.get(f"{BASE_URL}{endpoint}", timeout=5)
            print(f"   Sin Auth: Status {response.status_code}")
            if response.status_code == 200:
                try:
                    data = response.json()
                    if "data" in data and isinstance(data["data"], dict):
                        # Contar registros
                        keys = list(data["data"].keys())
                        print(f"   ✅ Retorna datos: {len(keys)} campos")
                        # Mostrar primeros campos
                        for key in keys[:3]:
                            val = data["data"][key]
                            if isinstance(val, (int, float)):
                                print(f"      - {key}: {val}")
                            elif isinstance(val, list):
                                print(f"      - {key}: [{len(val)} items]")
                            else:
                                print(f"      - {key}: {type(val).__name__}")
                except:
                    print(f"   ❌ Error al parsear JSON")
            else:
                print(f"   Mensaje: {response.text[:150]}")
        except Exception as e:
            print(f"   ❌ Error: {e}")

        # Con autenticación
        if token:
            try:
                response = requests.get(
                    f"{BASE_URL}{endpoint}", headers=headers, timeout=5
                )
                print(f"   Con Auth: Status {response.status_code}")
                if response.status_code == 200:
                    try:
                        data = response.json()
                        if "data" in data:
                            if isinstance(data["data"], dict):
                                # Contar registros
                                total = data["data"].get("total", 0)
                                print(f"   ✅ Retorna {total} registros")
                                # Mostrar estructura
                                if total > 0:
                                    items_key = [
                                        k
                                        for k in data["data"].keys()
                                        if k not in ["total", "page", "pages"]
                                    ]
                                    if items_key:
                                        first_item = (
                                            data["data"][items_key[0]][0]
                                            if data["data"][items_key[0]]
                                            else None
                                        )
                                        if first_item:
                                            print(
                                                f"      Primer item tiene campos: {list(first_item.keys())[:3]}"
                                            )
                    except:
                        print(f"   ❌ Error al parsear JSON")
            except Exception as e:
                print(f"   ❌ Error con auth: {e}")

        print()

    print("=" * 80)
    print("VERIFICACIÓN COMPLETADA")
    print("=" * 80)


if __name__ == "__main__":
    # Matar procesos previos
    kill_python_processes()

    # Iniciar servidor
    start_server()

    # Probar endpoints
    test_endpoints()

    # Limpiar
    print("\n🛑 Deteniendo servidor...")
    kill_python_processes()
