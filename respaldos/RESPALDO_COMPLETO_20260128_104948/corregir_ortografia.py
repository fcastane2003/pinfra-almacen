#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import io

# Configurar stdout para UTF-8
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

# Leer el archivo
with open("static/js/reportes.js", "r", encoding="utf-8") as f:
    content = f.read()

original_length = len(content)

# Hacer los reemplazos
replacements = [
    ('í"rdenes de Compra', "Órdenes de Compra"),
    ("NÂº", "Nº"),
]

for old, new in replacements:
    count = content.count(old)
    if count > 0:
        print(f'[OK] Reemplazando "{old}" → "{new}" ({count} ocurrencias)')
        content = content.replace(old, new)
    else:
        print(f'[!] No se encontró "{old}"')

# Escribir el archivo
with open("static/js/reportes.js", "w", encoding="utf-8") as f:
    f.write(content)

print(f"\n[COMPLETADO] Archivo actualizado exitosamente")
print(f"Tamaño original: {original_length} caracteres")
print(f"Tamaño nuevo: {len(content)} caracteres")
