#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para testear todos los endpoints y detectar errores 500
"""
import requests
import time
import json
from datetime import datetime

BASE_URL = "http://localhost:5000"
ENDPOINTS = {
    "Health & Status": [
        ("GET", "/health"),
        ("GET", "/api/health"),
        ("GET", "/api/status"),
        ("GET", "/api/version"),
    ],
    "Autenticación": [
        ("GET", "/api/auth/login", "Requiere POST"),
        ("POST", "/api/auth/login", {"username": "admin", "password": "admin"}),
        ("GET", "/api/auth/2fa/verify", "Requiere POST"),
    ],
    "Usuarios": [
        ("GET", "/api/usuarios"),
        ("GET", "/api/usuarios/perfil"),
        ("GET", "/api/usuarios/listar"),
    ],
    "Inventario": [
        ("GET", "/api/inventario"),
        ("GET", "/api/inventario/productos"),
        ("GET", "/api/inventario/ubicaciones"),
        ("GET", "/api/inventario/movimientos"),
    ],
    "Requisiciones": [
        ("GET", "/api/requisiciones"),
        ("GET", "/api/requisiciones/lista"),
        ("GET", "/api/requisiciones/estados"),
    ],
    "Compras": [
        ("GET", "/api/compras/proveedores"),
        ("GET", "/api/compras/ordenes"),
        ("GET", "/api/compras/facturas"),
    ],
    "Reportes": [
        ("GET", "/api/reportes/movimientos"),
        ("GET", "/api/reportes/inventario"),
        ("GET", "/api/reportes/requisiciones"),
    ],
    "Configuración": [
        ("GET", "/api/configuracion"),
        ("GET", "/api/configuracion/sistema"),
    ],
    "Monitoreo": [
        ("GET", "/api/monitoring/ready"),
        ("GET", "/api/monitoring/alive"),
        ("GET", "/metrics"),
        ("GET", "/api/metrics"),
    ],
}

HEADERS = {"Content-Type": "application/json", "Accept": "application/json"}


def test_endpoint(method, path, data=None):
    """Test un endpoint y retorna status y tiempo de respuesta"""
    try:
        url = BASE_URL + path
        if method == "GET":
            response = requests.get(url, headers=HEADERS, timeout=5)
        elif method == "POST":
            response = requests.post(
                url,
                headers=HEADERS,
                json=data if isinstance(data, dict) else None,
                timeout=5,
            )
        elif method == "PUT":
            response = requests.put(
                url,
                headers=HEADERS,
                json=data if isinstance(data, dict) else None,
                timeout=5,
            )
        elif method == "DELETE":
            response = requests.delete(url, headers=HEADERS, timeout=5)

        # Marcar como error si es 500
        status = (
            "✓ OK" if response.status_code < 400 else f"✗ HTTP {response.status_code}"
        )
        if response.status_code >= 500:
            status = f"✗✗ ERROR 500: {response.status_code}"
            try:
                error_data = response.json()
                return (
                    status,
                    response.status_code,
                    error_data.get("error", error_data.get("message", str(error_data))),
                )
            except:
                return status, response.status_code, response.text[:200]

        return status, response.status_code, response.elapsed.total_seconds()
    except requests.ConnectionError:
        return "✗ CONEXIÓN RECHAZADA", 0, "No hay respuesta del servidor"
    except requests.Timeout:
        return "✗ TIMEOUT", 0, "Servidor tardó más de 5 segundos"
    except Exception as e:
        return f"✗ ERROR: {type(e).__name__}", 0, str(e)[:100]


def main():
    print("=" * 80)
    print(
        "AUDITORÍA COMPLETA DE ENDPOINTS - "
        + datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )
    print("=" * 80)
    print("\nEsperando que el servidor esté listo...")

    # Esperar a que el servidor esté listo
    max_retries = 15
    for i in range(max_retries):
        try:
            response = requests.get(f"{BASE_URL}/health", timeout=2)
            print("✓ Servidor está listo\n")
            break
        except:
            if i < max_retries - 1:
                print(f"  Intento {i+1}/{max_retries}... esperando servidor...")
                time.sleep(1)
            else:
                print(
                    "✗ No se pudo conectar al servidor después de "
                    + str(max_retries)
                    + " intentos"
                )
                print(f"  BASE_URL: {BASE_URL}")
                return

    total_endpoints = 0
    total_ok = 0
    total_errors_500 = 0
    errors_found = {}

    for categoria, endpoints in ENDPOINTS.items():
        print(f"\n{'=' * 80}")
        print(f"CATEGORÍA: {categoria}")
        print(f"{'=' * 80}")

        for endpoint in endpoints:
            method = endpoint[0]
            path = endpoint[1]
            data = (
                endpoint[2]
                if len(endpoint) > 2 and isinstance(endpoint[2], dict)
                else None
            )

            status, code, detail = test_endpoint(method, path, data)
            total_endpoints += 1

            # Mostrar resultado
            print(f"  {method:6} {path:50} {status}")

            # Registrar si es un error
            if "500" in status:
                total_errors_500 += 1
                errors_found[f"{method} {path}"] = detail
                print(f"         Error: {detail}")
            elif (
                "OK" in status or "200" in status or "201" in status or "204" in status
            ):
                total_ok += 1
                if isinstance(detail, float):
                    print(f"         Tiempo: {detail:.3f}s")
            else:
                print(f"         Detalle: {detail}")

    # Resumen
    print(f"\n\n{'=' * 80}")
    print("RESUMEN DE AUDITORÍA")
    print(f"{'=' * 80}")
    print(f"Total de endpoints probados: {total_endpoints}")
    print(
        f"Endpoints OK: {total_ok} ({100*total_ok//total_endpoints if total_endpoints > 0 else 0}%)"
    )
    print(f"Errores 500: {total_errors_500}")

    if errors_found:
        print(f"\n{'⚠️ ERRORES ENCONTRADOS:':^80}")
        for endpoint, error in errors_found.items():
            print(f"\n  ✗ {endpoint}")
            print(f"    Error: {error}")
    else:
        print(f"\n{'✅ NO SE ENCONTRARON ERRORES 500':^80}")

    print("\n" + "=" * 80)


if __name__ == "__main__":
    main()
