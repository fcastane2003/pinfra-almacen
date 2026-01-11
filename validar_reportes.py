#!/usr/bin/env python3
"""
Validación completa del módulo REPORTES
"""
import os
import sys
import time
import subprocess
import requests
from pathlib import Path


def print_header(title):
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def check_file_exists(path, description):
    """Verificar si un archivo existe"""
    if os.path.exists(path):
        print(f"✅ {description}: {path}")
        return True
    else:
        print(f"❌ {description} NO ENCONTRADO: {path}")
        return False


def check_script_content(path, search_string, description):
    """Verificar si un archivo contiene una cadena específica"""
    try:
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
            if search_string in content:
                print(f"✅ {description}")
                return True
            else:
                print(f"❌ {description} - NOT FOUND")
                return False
    except Exception as e:
        print(f"❌ Error reading {path}: {e}")
        return False


def test_endpoints(endpoints, timeout=5):
    """Probar endpoints del servidor"""
    results = {}
    for endpoint in endpoints:
        try:
            r = requests.get(f"http://localhost:5000{endpoint}", timeout=timeout)
            results[endpoint] = r.status_code
            if r.status_code == 200:
                print(f"✅ {endpoint:<40} → {r.status_code}")
            elif r.status_code == 401:
                print(f"⚠️  {endpoint:<40} → {r.status_code} (Auth Required)")
            else:
                print(f"❌ {endpoint:<40} → {r.status_code}")
        except requests.exceptions.ConnectionError:
            print(f"❌ {endpoint:<40} → CONNECTION REFUSED")
            results[endpoint] = "CONNECTION_ERROR"
        except Exception as e:
            print(f"❌ {endpoint:<40} → ERROR: {str(e)[:30]}")
            results[endpoint] = "ERROR"
    return results


# =======================================
# VALIDACIÓN 1: Archivos
# =======================================
print_header("1. VALIDACIÓN DE ARCHIVOS")

base_path = Path(".")
files_to_check = [
    ("static/js/reportes_nuevo.js", "Script JavaScript nuevo"),
    ("templates/modules/reportes.html", "Template HTML"),
    ("src/routes/reportes.py", "Rutas de API"),
]

files_ok = 0
for path, desc in files_to_check:
    if check_file_exists(path, desc):
        files_ok += 1

# =======================================
# VALIDACIÓN 2: Contenido de Archivos
# =======================================
print_header("2. VALIDACIÓN DE CONTENIDO DE ARCHIVOS")

content_checks = [
    (
        "templates/modules/reportes.html",
        "reportes_nuevo.js",
        "HTML referencia a reportes_nuevo.js",
    ),
    (
        "static/js/reportes_nuevo.js",
        "cargarDatosReales",
        "Script tiene función cargarDatosReales",
    ),
    (
        "static/js/reportes_nuevo.js",
        "actualizarKPIs",
        "Script tiene función actualizarKPIs",
    ),
    (
        "static/js/reportes_nuevo.js",
        "/api/reportes/resumen",
        "Script consulta API resumen",
    ),
    (
        "static/js/reportes_nuevo.js",
        "/api/compras/facturas",
        "Script consulta API facturas",
    ),
    (
        "static/js/reportes_nuevo.js",
        "/api/requisiciones",
        "Script consulta API requisiciones",
    ),
]

content_ok = 0
for path, search, desc in content_checks:
    if check_script_content(path, search, desc):
        content_ok += 1

# =======================================
# VALIDACIÓN 3: Servidor Flask
# =======================================
print_header("3. VALIDACIÓN DEL SERVIDOR FLASK")

print("Iniciando servidor Flask...")
try:
    # Detener procesos Python existentes
    os.system(
        'powershell -Command "Get-Process python -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue 2>&1 | Out-Null"'
    )
    time.sleep(2)

    # Iniciar servidor
    print("Esperar 8 segundos para que el servidor se inicie...")
    process = subprocess.Popen(
        ["python", "app.py"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        cwd=str(base_path),
    )

    time.sleep(8)

    # Verificar si el proceso sigue corriendo
    if process.poll() is None:
        print("✅ Servidor Flask iniciado correctamente")
        server_ok = True
    else:
        print("❌ Servidor Flask se cerró inesperadamente")
        server_ok = False

except Exception as e:
    print(f"❌ Error iniciando servidor: {e}")
    server_ok = False

# =======================================
# VALIDACIÓN 4: Endpoints de API
# =======================================
print_header("4. VALIDACIÓN DE ENDPOINTS DE API")

endpoints_to_test = [
    "/api/status",
    "/api/reportes/resumen",
    "/api/compras/facturas?page=1&per_page=10",
    "/api/compras/ordenes?page=1&per_page=10",
    "/api/requisiciones?page=1&per_page=10",
    "/api/inventario/productos?page=1&per_page=20",
]

print("\nTesting endpoints...")
results = test_endpoints(endpoints_to_test)

working_endpoints = sum(1 for v in results.values() if v == 200)
print(f"\nEndpoints working: {working_endpoints}/{len(endpoints_to_test)}")

# =======================================
# VALIDACIÓN 5: Página HTML
# =======================================
print_header("5. VALIDACIÓN DE PÁGINA HTML")

try:
    r = requests.get("http://localhost:5000/reportes", timeout=5)
    if r.status_code == 200:
        print(f"✅ Página /reportes cargable: {r.status_code}")

        # Verificar que contiene elementos esperados
        if "reportes_nuevo.js" in r.text:
            print("✅ HTML contiene referencia a reportes_nuevo.js")
        else:
            print("❌ HTML NO contiene referencia a reportes_nuevo.js")

        if "kpiTotalLotes" in r.text:
            print("✅ HTML contiene elementos de KPI")
        else:
            print("❌ HTML NO contiene elementos de KPI")

        print(f"\nTamaño de la página: {len(r.text)} bytes")
    else:
        print(f"❌ Página /reportes retorna: {r.status_code}")
except Exception as e:
    print(f"❌ Error accediendo a /reportes: {e}")

# =======================================
# VALIDACIÓN 6: Inspección de Base de Datos
# =======================================
print_header("6. VALIDACIÓN DE BASE DE DATOS")

try:
    from database.models import Factura, Requisicion, Producto
    from app import app, db

    with app.app_context():
        # Contar registros
        num_facturas = Factura.query.count()
        num_requisiciones = Requisicion.query.count()
        num_productos = Producto.query.count()

        print(f"✅ Facturas en BD: {num_facturas}")
        print(f"✅ Requisiciones en BD: {num_requisiciones}")
        print(f"✅ Productos en BD: {num_productos}")

except Exception as e:
    print(f"⚠️  No se pudo inspeccionar BD: {e}")

# =======================================
# RESUMEN FINAL
# =======================================
print_header("RESUMEN FINAL")

total_checks = files_ok + content_ok + (1 if server_ok else 0) + working_endpoints + 3

print(
    f"""
Resultados de validación:
  
  Archivos:               {files_ok}/{len(files_to_check)} ✅
  Contenido:              {content_ok}/{len(content_checks)} ✅
  Servidor Flask:         {'✅' if server_ok else '❌'}
  Endpoints activos:      {working_endpoints}/{len(endpoints_to_test)} ✅
  
ESTADO GENERAL: 
"""
)

if (
    files_ok == len(files_to_check)
    and content_ok == len(content_checks)
    and server_ok
    and working_endpoints >= len(endpoints_to_test) - 1
):
    print("  ✅ MÓDULO REPORTES - TODO OPERATIVO")
else:
    print("  ⚠️  MÓDULO REPORTES - REQUIERE REVISIÓN")
    print("\nPosibles problemas:")
    if files_ok < len(files_to_check):
        print("  - Faltan archivos")
    if content_ok < len(content_checks):
        print("  - Archivos no tienen contenido esperado")
    if not server_ok:
        print("  - Servidor Flask no se inicia")
    if working_endpoints < len(endpoints_to_test) - 1:
        print("  - Endpoints no están respondiendo")

print("\n" + "=" * 70)

# Mantener servidor corriendo
print("\n⏳ Servidor sigue ejecutándose en http://localhost:5000")
print("   Presiona Ctrl+C para detener la validación")

try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print("\n\n✅ Validación completada")
    os.system(
        'powershell -Command "Get-Process python -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue 2>&1 | Out-Null"'
    )
    sys.exit(0)
