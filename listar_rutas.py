#!/usr/bin/env python3
"""
Listar rutas registradas
"""

from app import app

print("\n" + "=" * 80)
print("RUTAS REGISTRADAS EN EL BLUEPRINT DE INVENTARIO")
print("=" * 80 + "\n")

for rule in app.url_map.iter_rules():
    if "inventario" in rule.rule:
        methods = ", ".join(sorted(rule.methods - {"HEAD", "OPTIONS"}))
        print(f"{rule.rule:70} {methods}")

print("\n" + "=" * 80)
print("TOTAL: Listado completado")
print("=" * 80)
