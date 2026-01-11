#!/usr/bin/env python
"""
Script para verificar los endpoints de reportes y si retornan datos reales
"""

import sys
import os
import subprocess
import time
import requests
import json
from datetime import datetime

# Configuración
BASE_URL = "http://localhost:5000"
CREDENTIALS = {"correo": "admin@pinfra.com", "password": "Admin@123456"}


def log_print(msg, color="white"):
    """Imprimir con timestamp"""
    timestamp = datetime.now().strftime("%H:%M:%S")
    print(f"[{timestamp}] {msg}")


def login():
    """Intentar login y obtener token"""
    try:
        log_print("Intentando login...", "yellow")
        response = requests.post(
            f"{BASE_URL}/api/usuarios/login", json=CREDENTIALS, timeout=5
        )
        log_print(f"Status code: {response.status_code}", "yellow")

        if response.status_code == 200:
            data = response.json()
            if "data" in data and "token" in data["data"]:
                token = data["data"]["token"]
                log_print(f"✓ Login exitoso. Token obtenido", "green")
                return token

        log_print(f"✗ Login falló: {response.text}", "red")
        return None
    except Exception as e:
        log_print(f"✗ Error en login: {str(e)}", "red")
        return None


def test_endpoint(token, endpoint, params=None):
    """Probar un endpoint y verificar si retorna datos"""
    try:
        headers = {}
        if token:
            headers["Authorization"] = f"Bearer {token}"

        url = f"{BASE_URL}/api/reportes{endpoint}"
        log_print(f"\nProbando: {url}", "cyan")

        response = requests.get(url, headers=headers, params=params, timeout=5)

        log_print(f"Status: {response.status_code}", "yellow")

        # Analizar respuesta
        if response.status_code == 200:
            data = response.json()

            # Verificar estructura
            if "data" in data:
                num_items = len(data["data"]) if isinstance(data["data"], list) else 0
                log_print(f"✓ Respuesta válida - {num_items} items en 'data'", "green")

                if num_items > 0:
                    log_print(
                        f"  Primer item: {json.dumps(data['data'][0], indent=2)[:200]}...",
                        "green",
                    )
                else:
                    log_print(f"  ⚠ Sin datos (data vacío)", "yellow")
                    log_print(
                        f"  Respuesta completa: {json.dumps(data, indent=2)}", "white"
                    )

                return True, num_items
            else:
                log_print(
                    f"✗ Respuesta sin 'data': {json.dumps(data, indent=2)[:300]}", "red"
                )
                return False, 0
        else:
            log_print(f"✗ Error HTTP: {response.status_code}", "red")
            log_print(f"  Respuesta: {response.text[:300]}", "red")
            return False, 0

    except Exception as e:
        log_print(f"✗ Error: {str(e)}", "red")
        return False, 0


def main():
    log_print("=" * 60)
    log_print("DIAGNÓSTICO DE ENDPOINTS DE REPORTES", "cyan")
    log_print("=" * 60)

    # Esperar a que el servidor esté listo
    log_print("Esperando que el servidor esté listo...", "yellow")
    time.sleep(2)

    # Login
    token = login()
    if not token:
        log_print("No se puede continuar sin token", "red")
        sys.exit(1)

    # Probar endpoints
    endpoints = [
        ("/movimientos", {"page": 1, "per_page": 5}),
        ("/lotes-fifo", {"page": 1, "per_page": 5}),
        ("/balance-financiero", {}),
        ("/kpis", {}),
    ]

    results = {}
    for endpoint, params in endpoints:
        success, count = test_endpoint(token, endpoint, params)
        results[endpoint] = {"success": success, "count": count}

    # Resumen
    log_print("\n" + "=" * 60)
    log_print("RESUMEN", "cyan")
    log_print("=" * 60)

    for endpoint, result in results.items():
        status = "✓ OK" if result["success"] else "✗ ERROR"
        items = f"({result['count']} items)" if result["count"] > 0 else "(sin datos)"
        log_print(f"{status} {endpoint} {items}")

    # Determinar si hay problema
    total_ok = sum(1 for r in results.values() if r["success"])
    total_endpoints = len(results)

    if total_ok == total_endpoints:
        log_print(f"\n✓ TODOS LOS ENDPOINTS FUNCIONAN", "green")
    else:
        log_print(f"\n✗ {total_endpoints - total_ok} endpoint(s) con problemas", "red")

    # Verificar si hay datos
    endpoints_sin_datos = [
        e for e, r in results.items() if r["success"] and r["count"] == 0
    ]
    if endpoints_sin_datos:
        log_print(
            f"\n⚠ Endpoints sin datos: {', '.join(endpoints_sin_datos)}", "yellow"
        )
        log_print(
            "→ Esto significa que la base de datos NO tiene datos de prueba", "yellow"
        )


if __name__ == "__main__":
    main()
