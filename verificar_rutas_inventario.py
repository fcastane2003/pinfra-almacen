#!/usr/bin/env python3
"""
Verificar todas las rutas de /api/inventario
"""

import sys

sys.path.insert(0, ".")

# Crear la app fresca
from app import create_app

app = create_app("development")

print("\n" + "=" * 100)
print("RUTAS DE /api/inventario")
print("=" * 100 + "\n")

inv_routes = []
for rule in app.url_map.iter_rules():
    if "/api/inventario" in rule.rule:
        methods = ", ".join(sorted(rule.methods - {"HEAD", "OPTIONS"}))
        inv_routes.append((rule.rule, methods))

inv_routes.sort()

if inv_routes:
    print(f"Total rutas encontradas: {len(inv_routes)}\n")
    for rule, methods in inv_routes:
        print(f"{rule:70} {methods}")
else:
    print("NO SE ENCONTRARON RUTAS")

print("\n" + "=" * 100)
