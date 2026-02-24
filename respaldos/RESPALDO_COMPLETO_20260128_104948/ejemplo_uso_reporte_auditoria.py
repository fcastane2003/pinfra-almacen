#!/usr/bin/env python3
"""
Ejemplo de uso del módulo de reportes de auditoría
Muestra cómo usar los endpoints para generar y descargar reportes
"""

import requests
import json

BASE_URL = "http://localhost:5000"

# Primero, hacer login
print("\n" + "=" * 70)
print("1. AUTENTICACIÓN")
print("=" * 70)

login_response = requests.post(
    f"{BASE_URL}/api/auth/login", json={"username": "admin", "password": "admin123"}
)

if login_response.status_code != 200:
    print("[ERROR] No se pudo autenticar")
    print(f"Respuesta: {login_response.text}")
    exit(1)

token = login_response.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}

print("[OK] Autenticación exitosa")
print(f"    Token: {token[:50]}...")

# Generar reporte completo
print("\n" + "=" * 70)
print("2. GENERAR REPORTE COMPLETO")
print("=" * 70)

response = requests.post(
    f"{BASE_URL}/api/reportes-auditoria/generar",
    headers=headers,
    json={"completo": True},
)

print(f"Status: {response.status_code}")
if response.status_code == 200:
    resultado = response.json()
    print("[OK] Reporte generado exitosamente")
    print(f"    Archivo: {resultado['archivo']}")
    print(f"    Total líneas: {resultado['total_lineas']}")
    print(f"    Total requisiciones: {resultado['total_requisiciones']}")
    print("\n    Estadísticas:")
    print(
        f"      OK: {resultado['estadisticas']['ok']} ({resultado['estadisticas']['ok_porcentaje']}%)"
    )
    print(
        f"      PARCIAL: {resultado['estadisticas']['parcial']} ({resultado['estadisticas']['parcial_porcentaje']}%)"
    )
    print(
        f"      FALLO: {resultado['estadisticas']['fallo']} ({resultado['estadisticas']['fallo_porcentaje']}%)"
    )
else:
    print(f"[ERROR] {response.json()}")

# Generar reporte por rango
print("\n" + "=" * 70)
print("3. GENERAR REPORTE POR RANGO (REQ-001 A REQ-050)")
print("=" * 70)

response = requests.post(
    f"{BASE_URL}/api/reportes-auditoria/generar",
    headers=headers,
    json={"numero_inicio": 1, "numero_fin": 50},
)

print(f"Status: {response.status_code}")
if response.status_code == 200:
    resultado = response.json()
    print("[OK] Reporte generado exitosamente")
    print(f"    Archivo: {resultado['archivo']}")
    print(f"    Total líneas: {resultado['total_lineas']}")
    print(f"    Total requisiciones: {resultado['total_requisiciones']}")
else:
    print(f"[ERROR] {response.json()}")

# Listar reportes
print("\n" + "=" * 70)
print("4. LISTAR REPORTES DISPONIBLES")
print("=" * 70)

response = requests.get(f"{BASE_URL}/api/reportes-auditoria/listar", headers=headers)

print(f"Status: {response.status_code}")
if response.status_code == 200:
    resultado = response.json()
    print(f"[OK] Total reportes: {resultado['total']}")
    print("\nReportes disponibles:")
    for i, reporte in enumerate(resultado["reportes"][:5], 1):  # Mostrar los primeros 5
        print(f"\n  {i}. {reporte['nombre']}")
        print(f"     Tamaño: {reporte['tamaño_bytes']} bytes")
        print(f"     Creado: {reporte['fecha_creacion']}")
else:
    print(f"[ERROR] {response.json()}")

# Descargar un reporte
print("\n" + "=" * 70)
print("5. DESCARGAR REPORTE")
print("=" * 70)

# Obtener el nombre del primer reporte
response = requests.get(f"{BASE_URL}/api/reportes-auditoria/listar", headers=headers)

if response.status_code == 200 and response.json()["total"] > 0:
    nombre_archivo = response.json()["reportes"][0]["nombre"]

    print(f"Descargando: {nombre_archivo}")

    response = requests.get(
        f"{BASE_URL}/api/reportes-auditoria/descargar/{nombre_archivo}", headers=headers
    )

    if response.status_code == 200:
        # Guardar archivo localmente
        ruta_local = f"DESCARGADO_{nombre_archivo}"
        with open(ruta_local, "wb") as f:
            f.write(response.content)

        print(f"[OK] Archivo descargado: {ruta_local}")
        print(f"    Tamaño: {len(response.content)} bytes")
    else:
        print(f"[ERROR] No se pudo descargar: {response.json()}")
else:
    print("[WARNING] No hay reportes disponibles para descargar")

print("\n" + "=" * 70)
print("DEMOSTRACIÓN COMPLETADA")
print("=" * 70 + "\n")
