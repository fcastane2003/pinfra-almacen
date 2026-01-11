#!/usr/bin/env python3
"""Revisar errores en cada módulo de forma independiente"""

import sys
import os
from pathlib import Path

print("=" * 80)
print("AUDITORÍA DE MÓDULOS - VERIFICACIÓN DE ERRORES 500")
print("=" * 80)

# Cambiar a directorio del proyecto
os.chdir(Path(__file__).parent)
sys.path.insert(0, str(Path.cwd()))

# Test 1: Importar la app
print("\n1. CARGANDO APLICACIÓN...")
try:
    from app import app, db

    print("   ✓ Aplicación cargada")
except Exception as e:
    print(f"   ✗ Error: {e}")
    sys.exit(1)

# Test 2: Revisar modelos que existen
print("\n2. REVISANDO MODELOS DISPONIBLES...")
models_exist = {}
models_files = {
    "usuarios.py": ["Usuario", "Rol", "Area", "Turno"],
    "inventario.py": [
        "Producto",
        "Ubicacion",
        "Lote",
        "MovimientoInventario",
        "PoliticasInventario",
    ],
    "requisiciones.py": ["Requisicion", "RequisicionDetalle"],
    "compras.py": ["Proveedor", "OrdenCompra", "Factura"],
    "auditoria.py": ["Auditoria", "AuditoriaLog"],
    "alertas.py": ["Alerta"],
}

for module_file, classes in models_files.items():
    module_name = module_file.replace(".py", "")
    try:
        module = __import__(f"src.models.{module_name}", fromlist=classes)
        missing = []
        for cls in classes:
            if not hasattr(module, cls):
                missing.append(cls)
        if missing:
            print(f"   ⚠ {module_name}: faltan {missing}")
        else:
            print(f"   ✓ {module_name}")
        models_exist[module_name] = len(missing) == 0
    except ImportError as e:
        print(f"   ✗ {module_name}: {str(e)[:60]}")
        models_exist[module_name] = False

# Test 3: Iniciar servidor y probar endpoints
print("\n3. INICIANDO SERVIDOR Y PROBANDO ENDPOINTS...")
import subprocess
import time
import json

# Iniciar servidor
print("   Iniciando servidor Flask...")
server_process = subprocess.Popen(
    [sys.executable, "app.py"],
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
    text=True,
    bufsize=1,
)

# Esperar a que se inicie
time.sleep(4)

if server_process.poll() is not None:
    # El proceso terminó
    stderr = server_process.stderr.read() if server_process.stderr else "N/A"
    print(f"   ✗ El servidor no se inició. Error:\n{stderr[:200]}")
else:
    print("   ✓ Servidor iniciado")

    # Probar endpoints
    endpoints_test = [
        ("/api/health", "Health Check"),
        ("/api/status", "Status"),
        ("/api/inventario/productos", "Productos"),
        ("/api/compras/proveedores", "Proveedores"),
        ("/api/compras/ordenes", "Órdenes"),
        ("/api/requisiciones", "Requisiciones"),
        ("/api/usuarios", "Usuarios"),
    ]

    print("\n   Probando endpoints:")

    import socket

    try:
        sock = socket.create_connection(("127.0.0.1", 5000), timeout=2)
        sock.close()

        # Si conecta, probar endpoints
        import urllib.request
        import urllib.error

        errors_found = []
        for endpoint, name in endpoints_test:
            try:
                response = urllib.request.urlopen(
                    f"http://127.0.0.1:5000{endpoint}", timeout=3
                )
                status = response.getcode()
                if status == 200:
                    print(f"      ✓ {name}: {status}")
                else:
                    print(f"      ○ {name}: {status}")
            except urllib.error.HTTPError as e:
                if e.code == 500:
                    print(f"      ✗ {name}: 500 ERROR")
                    errors_found.append((name, endpoint, e.code))
                elif e.code in [401, 403]:
                    print(f"      ○ {name}: {e.code} (auth)")
                else:
                    print(f"      ○ {name}: {e.code}")
            except Exception as e:
                print(f"      ✗ {name}: {type(e).__name__}")

        # Resumen
        print("\n" + "=" * 80)
        if errors_found:
            print(f"❌ ENCONTRADOS {len(errors_found)} ERRORES 500:")
            for name, endpoint, code in errors_found:
                print(f"   - {name} ({endpoint})")
        else:
            print("✅ NO SE ENCONTRARON ERRORES 500")

    except socket.error:
        print(f"   ✗ No se puede conectar a puerto 5000")

    finally:
        server_process.terminate()
        server_process.wait(timeout=2)

print("=" * 80)
