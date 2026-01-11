#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Script para iniciar el servidor Flask y verificar carga de CSS
"""

import sys
import os
import time
import subprocess
import requests
from pathlib import Path

sys.path.insert(0, r"c:\Users\francisco.castaneda\almacen-pinfra")

print("=" * 80)
print("RESTAURACION DE COLORES - PRUEBA DE CARGA")
print("=" * 80)

# 1. Verificar que los archivos CSS existen
print("\n[1] Verificando archivos CSS...")
css_files = [
    "static/css/master-colors.css",
    "static/css/pinfra-branding.css",
    "static/css/dashboard-branding.css",
    "static/css/corporate.css",
    "static/css/modulos-branding.css",
    "static/css/visibility-fix.css",
]

all_exist = True
for css_file in css_files:
    path = f"c:\\Users\\francisco.castaneda\\almacen-pinfra\\{css_file}"
    if os.path.exists(path):
        size = os.path.getsize(path)
        print(f"  ✓ {css_file:<40} ({size:,} bytes)")
    else:
        print(f"  ✗ {css_file:<40} NO EXISTE")
        all_exist = False

if not all_exist:
    print("\n[ERROR] Faltan archivos CSS")
    sys.exit(1)

# 2. Verificar colores en los archivos
print("\n[2] Verificando paleta de colores en CSS...")
colors_to_check = {
    "#003366": "Azul Corporativo Primario",
    "#0066CC": "Azul Medio/Acentos",
    "#28a745": "Verde (Éxito)",
    "#ffc107": "Amarillo (Advertencia)",
    "#dc3545": "Rojo (Peligro)",
    "#17a2b8": "Cyan (Información)",
}

for css_file in ["static/css/corporate.css", "static/css/master-colors.css"]:
    path = f"c:\\Users\\francisco.castaneda\\almacen-pinfra\\{css_file}"
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()
        print(f"\n  En {css_file}:")
        for color, name in colors_to_check.items():
            count = content.count(color)
            if count > 0:
                print(f"    ✓ {color} ({name}): {count} veces")
            else:
                print(f"    ! {color} ({name}): NO ENCONTRADO")

print("\n[3] Próximos pasos:")
print("  1. Iniciar servidor: python app.py")
print("  2. Abrir navegador: http://localhost:5000")
print("  3. Hacer Ctrl+F5 para limpiar cache del navegador")
print("  4. Verificar que aparezcan los colores azules corporativos")

print("=" * 80)
