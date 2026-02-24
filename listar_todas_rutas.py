#!/usr/bin/env python3
"""
Listar TODAS las rutas registradas
"""

from app import app

print("\n" + "=" * 100)
print("TODAS LAS RUTAS REGISTRADAS")
print("=" * 100 + "\n")

routes = []
for rule in app.url_map.iter_rules():
    methods = ", ".join(sorted(rule.methods - {"HEAD", "OPTIONS"}))
    routes.append((rule.rule, methods))

# Ordenar por rule
routes.sort()

for rule, methods in routes:
    print(f"{rule:80} {methods}")

print("\n" + "=" * 100)
print(f"TOTAL: {len(routes)} rutas registradas")
print("=" * 100)

# Ahora buscar específicamente las de inventario
print("\n" + "=" * 100)
print("RUTAS DE INVENTARIO")
print("=" * 100 + "\n")

inv_routes = [r for r in routes if "inventario" in r[0].lower()]

if inv_routes:
    for rule, methods in inv_routes:
        print(f"{rule:80} {methods}")
else:
    print("NO SE ENCONTRARON RUTAS DE INVENTARIO")

print("\n")
