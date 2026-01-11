#!/usr/bin/env python
"""
Corregir rutas duplicadas en requisiciones.py
Cambiar /requisiciones/<id> por /<id>
"""

import re

# Leer el archivo
with open("src/routes/requisiciones.py", "r", encoding="utf-8-sig") as f:
    content = f.read()

# Búsquedas y reemplazos para corregir las rutas duplicadas
replacements = [
    (
        r'@requisiciones_bp\.route\("/requisiciones/<int:id>"',
        '@requisiciones_bp.route("/<int:id>"',
    ),
    (
        r'@requisiciones_bp\.route\("/requisiciones/<int:id>/validar"',
        '@requisiciones_bp.route("/<int:id>/validar"',
    ),
    (
        r'@requisiciones_bp\.route\("/requisiciones/<int:id>/aprobar"',
        '@requisiciones_bp.route("/<int:id>/aprobar"',
    ),
    (
        r'@requisiciones_bp\.route\("/requisiciones/<int:id>/entregar"',
        '@requisiciones_bp.route("/<int:id>/entregar"',
    ),
    (
        r'@requisiciones_bp\.route\("/requisiciones/<int:id>/recibir"',
        '@requisiciones_bp.route("/<int:id>/recibir"',
    ),
    (
        r'@requisiciones_bp\.route\("/requisiciones/<int:id>/rechazar"',
        '@requisiciones_bp.route("/<int:id>/rechazar"',
    ),
    (
        r'@requisiciones_bp\.route\("/requisiciones/<int:id>/exportar-pdf"',
        '@requisiciones_bp.route("/<int:id>/exportar-pdf"',
    ),
    (
        r'@requisiciones_bp\.route\("/requisiciones/<int:id>/exportar-excel"',
        '@requisiciones_bp.route("/<int:id>/exportar-excel"',
    ),
]

modified_content = content
for pattern, replacement in replacements:
    modified_content = re.sub(pattern, replacement, modified_content)

# Verificar que se hicieron cambios
if modified_content != content:
    print("✅ Se encontraron y corrigieron rutas duplicadas:")

    # Mostrar cambios
    for pattern, replacement in replacements:
        if re.search(pattern, content):
            print(f"   {pattern}")
            print(f"   → {replacement}")
            print()

    # Escribir el archivo corregido
    with open("src/routes/requisiciones.py", "w", encoding="utf-8-sig") as f:
        f.write(modified_content)

    print("\n✅ Archivo src/routes/requisiciones.py actualizado correctamente")
else:
    print("❌ No se encontraron rutas duplicadas para corregir")

# Verificar que quedó bien
print("\n[VERIFICACIÓN]")
print("Rutas correctas que deberían existir:")

with open("src/routes/requisiciones.py", "r", encoding="utf-8-sig") as f:
    content = f.read()

rutas = re.findall(r'@requisiciones_bp\.route\("([^"]+)"', content)
for ruta in sorted(set(rutas)):
    print(f"  /api/requisiciones{ruta}")
