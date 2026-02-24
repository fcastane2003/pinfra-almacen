#!/usr/bin/env python3
"""
Script para diagnosticar por qué la barra de búsqueda no aparece en requisiciones.html
"""

import os
from pathlib import Path

# Ruta del archivo
template_path = Path(__file__).parent / "templates" / "modules" / "requisiciones.html"

print(f"Verificando: {template_path}")
print(f"¿Existe el archivo? {template_path.exists()}")

if template_path.exists():
    with open(template_path, "r", encoding="utf-8") as f:
        content = f.read()

    # Buscar el elemento de búsqueda
    if "campoBusquedaRequisicion" in content:
        print("✓ Se encontró 'campoBusquedaRequisicion' en el HTML")

        # Contar cuántas veces aparece
        count = content.count("campoBusquedaRequisicion")
        print(f"  Aparece {count} veces")

        # Encontrar la línea
        lines = content.split("\n")
        for i, line in enumerate(lines, 1):
            if "campoBusquedaRequisicion" in line:
                print(f"  Línea {i}: {line.strip()}")
    else:
        print("✗ NO se encontró 'campoBusquedaRequisicion' en el HTML")

    # Buscar input-group
    if "input-group" in content:
        print("✓ Se encontró 'input-group' (estructura Bootstrap)")
    else:
        print("✗ NO se encontró 'input-group'")

    # Buscar card-header
    if "card-header" in content:
        print("✓ Se encontró 'card-header'")
    else:
        print("✗ NO se encontró 'card-header'")

    print(f"\nTamaño del archivo: {len(content)} caracteres")
else:
    print("✗ El archivo NO existe")
