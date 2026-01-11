#!/usr/bin/env python3
"""Auditoría completa de todos los módulos para encontrar errores"""

import sys
import traceback
from pathlib import Path

print("=" * 80)
print("AUDITORÍA COMPLETA DE MÓDULOS DEL SISTEMA")
print("=" * 80)

# Intentar importar la aplicación
print("\n1. CARGANDO APLICACIÓN FLASK...")
try:
    from app import app, db
    from flask import Flask

    print("   ✓ Aplicación Flask cargada correctamente")
except Exception as e:
    print(f"   ✗ Error cargando aplicación: {e}")
    traceback.print_exc()
    sys.exit(1)

# Intentar importar todos los modelos
print("\n2. CARGANDO MODELOS...")
models_to_test = [
    ("usuarios", "from src.models.usuarios import Usuario"),
    (
        "inventario",
        "from src.models.inventario import Producto, Almacen, PoliticasInventario",
    ),
    (
        "requisiciones",
        "from src.models.requisiciones import Requisicion, RequisicionDetalle",
    ),
    ("compras", "from src.models.compras import Proveedor, OrdenCompra, Factura"),
    ("reportes", "from src.models.reportes import Movimiento"),
    ("configuracion", "from src.models.configuracion import Permiso, Rol"),
]

failed_models = []
for name, import_stmt in models_to_test:
    try:
        exec(import_stmt)
        print(f"   ✓ {name.upper()}")
    except Exception as e:
        print(f"   ✗ {name.upper()}: {str(e)[:80]}")
        failed_models.append((name, str(e)))

# Verificar que la BD esté accesible
print("\n3. VERIFICANDO BASE DE DATOS...")
try:
    with app.app_context():
        result = db.session.execute(db.text("SELECT 1"))
        print("   ✓ Conexión a base de datos OK")

        # Contar registros en tablas principales
        tables = [
            "usuarios",
            "productos",
            "proveedores",
            "requisiciones",
            "ordenes_compra",
            "facturas",
        ]
        for table in tables:
            try:
                count = db.session.execute(
                    db.text(f"SELECT COUNT(*) FROM {table}")
                ).scalar()
                print(f"      {table}: {count} registros")
            except Exception as e:
                print(f"      {table}: ERROR - {str(e)[:60]}")
except Exception as e:
    print(f"   ✗ Error BD: {e}")
    traceback.print_exc()

# Iniciar servidor en background y probar endpoints
print("\n4. INICIANDO SERVIDOR Y PROBANDO ENDPOINTS...")
import subprocess
import time
import requests

# Iniciar servidor
server_process = subprocess.Popen(
    [sys.executable, "app.py"],
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    cwd=str(Path.cwd()),
)

time.sleep(3)  # Esperar a que inicie

# Endpoints a probar
endpoints = [
    # Autenticación
    ("/api/auth/status", "GET", "Autenticación"),
    # Inventario
    ("/api/inventario/productos", "GET", "Productos"),
    ("/api/inventario/almacenes", "GET", "Almacenes"),
    # Compras
    ("/api/compras/proveedores", "GET", "Proveedores"),
    ("/api/compras/ordenes", "GET", "Órdenes de Compra"),
    ("/api/compras/facturas", "GET", "Facturas"),
    # Requisiciones
    ("/api/requisiciones", "GET", "Requisiciones"),
    # Reportes
    ("/api/reportes/resumen", "GET", "Reportes"),
    # Usuarios
    ("/api/usuarios", "GET", "Usuarios"),
]

print("\n   Probando endpoints...")
endpoint_errors = []

for endpoint, method, name in endpoints:
    try:
        if method == "GET":
            response = requests.get(f"http://127.0.0.1:5000{endpoint}", timeout=3)
            status = response.status_code
            if status == 200:
                print(f"      ✓ {name}: {status}")
            elif status == 500:
                print(f"      ✗ {name}: {status} ERROR")
                endpoint_errors.append((name, endpoint, status, response.text[:200]))
            elif status in [401, 403]:
                print(f"      ○ {name}: {status} (requiere auth)")
            else:
                print(f"      ○ {name}: {status}")
    except requests.exceptions.ConnectionRefusedError:
        print(f"      ✗ {name}: No connection to server")
    except Exception as e:
        print(f"      ✗ {name}: {str(e)[:60]}")

server_process.terminate()

# Resumen de problemas
print("\n" + "=" * 80)
print("RESUMEN DE PROBLEMAS ENCONTRADOS")
print("=" * 80)

if failed_models:
    print(f"\n❌ MODELOS CON ERRORES ({len(failed_models)}):")
    for model, error in failed_models:
        print(f"   - {model.upper()}: {error[:80]}")

if endpoint_errors:
    print(f"\n❌ ENDPOINTS CON ERROR 500 ({len(endpoint_errors)}):")
    for name, endpoint, status, response in endpoint_errors:
        print(f"   - {name} ({endpoint})")
        print(f"     {response[:100]}...")

if not failed_models and not endpoint_errors:
    print("\n✅ ¡SIN ERRORES DETECTADOS! Todos los módulos funcionan correctamente.")

print("\n" + "=" * 80)
