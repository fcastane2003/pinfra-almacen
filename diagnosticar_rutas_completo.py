#!/usr/bin/env python
"""
DIAGNOSTICAR PROBLEMA DE RUTAS - Análisis completo
Verifica qué está llamando el frontend y qué responde el backend
"""

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from app import create_app, db
from flask import request

app = create_app()

print("\n" + "=" * 80)
print("ANÁLISIS DE RUTAS DEL SISTEMA - DIAGNÓSTICO COMPLETO")
print("=" * 80)

with app.app_context():
    print("\n[1] RUTAS REGISTRADAS EN LA APLICACIÓN:")
    print("-" * 80)

    # Obtener todas las rutas
    routes = []
    for rule in app.url_map.iter_rules():
        if rule.endpoint != "static":
            routes.append(
                {
                    "rule": str(rule),
                    "endpoint": rule.endpoint,
                    "methods": list(rule.methods - {"HEAD", "OPTIONS"}),
                }
            )

    # Agrupar por prefijo
    by_prefix = {}
    for route in routes:
        prefix = (
            route["rule"].split("/")[1] if len(route["rule"].split("/")) > 1 else "root"
        )
        if prefix not in by_prefix:
            by_prefix[prefix] = []
        by_prefix[prefix].append(route)

    for prefix in sorted(by_prefix.keys()):
        print(f"\n  [{prefix}]")
        for route in sorted(by_prefix[prefix], key=lambda x: x["rule"]):
            methods = ", ".join(sorted(route["methods"]))
            print(f"    {route['rule']:60s} [{methods}]")

    print(f"\n  Total de rutas: {len(routes)}")

print("\n" + "=" * 80)
print("[2] ANÁLISIS DE BLUEPRINTS:")
print("-" * 80)

# Importar los blueprints para inspeccionar
from src.routes import (
    auth_bp,
    auth_2fa_bp,
    inventario_bp,
    requisiciones_bp,
    usuarios_bp,
    compras_bp,
    reportes_bp,
    configuracion_bp,
    modulos_bp,
    permisos_bp,
    proveedores_bp,
    alertas_bp,
    sistema_bp,
    ia_bp,
)

blueprints = [
    ("auth_bp", auth_bp),
    ("auth_2fa_bp", auth_2fa_bp),
    ("inventario_bp", inventario_bp),
    ("requisiciones_bp", requisiciones_bp),
    ("usuarios_bp", usuarios_bp),
    ("compras_bp", compras_bp),
    ("reportes_bp", reportes_bp),
    ("configuracion_bp", configuracion_bp),
    ("modulos_bp", modulos_bp),
    ("permisos_bp", permisos_bp),
    ("proveedores_bp", proveedores_bp),
    ("alertas_bp", alertas_bp),
    ("sistema_bp", sistema_bp),
    ("ia_bp", ia_bp),
]

for name, bp in blueprints:
    print(f"\n  {name}:")
    print(f"    - Name: {bp.name}")
    print(f"    - URL Prefix: {bp.url_prefix}")
    print(f"    - Rutas:")

    if bp.deferred_functions:
        for rule in bp.url_map.iter_rules():
            if rule.endpoint != "static":
                methods = ", ".join(sorted(rule.methods - {"HEAD", "OPTIONS"}))
                full_path = f"{bp.url_prefix or ''}{rule.rule}".replace("//", "/")
                print(f"      {full_path:50s} [{methods}]  (endpoint: {rule.endpoint})")

print("\n" + "=" * 80)
print("[3] PROBLEMA IDENTIFICADO:")
print("-" * 80)

# Detectar rutas duplicadas con /api/xxx/api/xxx
problematic_routes = []
for route in routes:
    rule_str = str(route["rule"])
    # Buscar patrones como /api/requisiciones/api/requisiciones
    if rule_str.count("/api/") > 1:
        problematic_routes.append(rule_str)

if problematic_routes:
    print("\n  ❌ RUTAS DUPLICADAS ENCONTRADAS (PROBLEMA CRÍTICO):")
    for route in sorted(set(problematic_routes)):
        print(f"    - {route}")
else:
    print("\n  ✅ No se encontraron rutas duplicadas con /api/xxx/api/xxx")

print("\n" + "=" * 80)
print("[4] ENDPOINT QUE EL FRONTEND ESTÁ LLAMANDO:")
print("-" * 80)

# El frontend está llamando:
# GET api/requisiciones/requisiciones?page=1&per_page=10
# Esto significa que espera: /api/requisiciones/requisiciones/

# Buscar esta ruta
expected_endpoint = "/api/requisiciones/requisiciones"
print(f"\n  Frontend intenta acceder a: GET {expected_endpoint}?page=1&per_page=10")
print(f"  ¿Existe esta ruta? ", end="")

exists = any(str(route["rule"]).startswith(expected_endpoint) for route in routes)
if exists:
    print("✅ SÍ (está registrada)")
    for route in routes:
        if str(route["rule"]).startswith(expected_endpoint):
            print(f"    {route['rule']} {route['methods']}")
else:
    print("❌ NO (está FALTANDO)")

    # Buscar alternativas
    print(f"\n  Alternativas que SÍ existen:")
    for route in routes:
        if "requisiciones" in str(route["rule"]).lower():
            print(f"    {route['rule']} {route['methods']}")

print("\n" + "=" * 80)
print("[5] SOLUCIÓN:")
print("-" * 80)

print(
    """
  El problema es que el frontend está llamando:
  GET /api/requisiciones/requisiciones

  Pero debería estar llamando:
  GET /api/requisiciones

  Opciones de corrección:
  
  A) Corrección en el BACKEND (requisiciones.py):
     1. El blueprint tiene url_prefix="/api/requisiciones"
     2. La ruta GET "/" debería retornar la lista de requisiciones
     3. Verificar que la ruta es: @requisiciones_bp.route("/", methods=["GET"])
     
  B) Corrección en el FRONTEND (requisiciones.js):
     1. Cambiar la URL de:
        api/requisiciones/requisiciones?page=1&per_page=10
     a:
        api/requisiciones?page=1&per_page=10
"""
)

print("\n" + "=" * 80)
print("[6] VERIFICACIÓN DEL ARCHIVO requisiciones.py:")
print("-" * 80)

# Leer el archivo para ver las rutas definidas
try:
    with open("src/routes/requisiciones.py", "r") as f:
        content = f.read()

    # Buscar todas las rutas definidas
    import re

    rutas = re.findall(r'@requisiciones_bp\.route\(["\']([^"\']+)["\']', content)

    print(f"\n  Rutas encontradas en requisiciones.py:")
    for ruta in rutas:
        print(f"    @requisiciones_bp.route('{ruta}')")

    # Verificar si hay una ruta "/" con GET
    if "/" in rutas:
        print(f"\n  ✅ Existe ruta '/' para GET requisiciones")
    else:
        print(f"\n  ❌ NO existe ruta '/' para GET requisiciones")
        print(f"     Las rutas definidas son: {rutas}")

except Exception as e:
    print(f"  Error al leer requisiciones.py: {e}")

print("\n" + "=" * 80 + "\n")
