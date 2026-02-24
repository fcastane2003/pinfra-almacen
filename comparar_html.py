#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Comparar HTML local vs HTML que sirve el servidor
"""

import requests
import os
from difflib import unified_diff

print("=" * 100)
print("COMPARACIÓN: HTML LOCAL vs HTML DEL SERVIDOR")
print("=" * 100)

# 1. Obtener HTML local
print("\n[1] Leyendo HTML local...")
html_local_path = "templates/modules/inventario.html"
with open(html_local_path, "r", encoding="utf-8") as f:
    html_local = f.read()
print(f"  ✓ HTML local leído ({len(html_local)} bytes)")

# 2. Obtener HTML del servidor (intentar con diferentes rutas)
print("\n[2] Obteniendo HTML del servidor...")
html_servidor = None
urls_intentar = [
    ("http://localhost:5000/inventario", "Ruta /inventario"),
    ("http://localhost:5000/static/modules/inventario.html", "Ruta estática directa"),
    ("http://127.0.0.1:5000/inventario", "Localhost 127.0.0.1"),
]

for url, desc in urls_intentar:
    try:
        print(f"  [{desc}] {url}...", end=" ")
        resp = requests.get(url, timeout=3)
        if resp.status_code == 200:
            html_servidor = resp.text
            print(f"✓ Obtenido ({len(html_servidor)} bytes)")
            print(f"    Status: {resp.status_code}")
            break
        else:
            print(f"Status {resp.status_code}")
    except Exception as e:
        print(f"Error: {str(e)[:30]}")

if not html_servidor:
    print("\n✗ No se pudo obtener HTML del servidor")
    print("  Continuaremos comparando archivos locales...")
    exit(1)

# 3. Comparar
print("\n[3] Comparando contenido...")

# Buscar elementos clave en ambos
elementos_buscar = [
    'id="campoBusqueda"',
    'id="btnLimpiarBusqueda"',
    'id="grupoLetras"',
    "?v=5.0",
]

print("\n  ELEMENTO LOCAL - SERVIDOR")
print("  " + "-" * 80)
for elemento in elementos_buscar:
    en_local = elemento in html_local
    en_servidor = elemento in html_servidor

    local_str = "✓ SÍ" if en_local else "✗ NO"
    servidor_str = "✓ SÍ" if en_servidor else "✗ NO"

    estado = "✓ IGUAL" if (en_local == en_servidor) else "✗ DIFERENTE"

    print(f"  {elemento[:40]:40} | {local_str:6} | {servidor_str:6} | {estado}")

# 4. Análisis detallado
print("\n[4] Análisis detallado...")

if 'id="campoBusqueda"' not in html_servidor:
    print("\n  ✗✗✗ PROBLEMA CRÍTICO ENCONTRADO ✗✗✗")
    print("  El servidor NO está sirviendo el archivo actualizado")
    print("\n  Esto significa:")
    print("  1. Flask está usando un archivo DIFERENTE")
    print("  2. O está cacheando internamente")
    print("  3. O se está sirviendo desde otra ubicación")

    print("\n  Búsqueda de causa:")

    # Buscar patrones viejos
    patrones_viejos = [
        '<form id="formBusqueda"',
        'class="busqueda-header"',
        'placeholder="Búsqueda de inventario"',
    ]

    print("\n  Patrones VIEJOS encontrados en servidor:")
    for patron in patrones_viejos:
        if patron in html_servidor:
            print(f"    ✓ Encontrado: {patron}")

    print("\n  SOLUCIÓN NECESARIA:")
    print("  Necesito revisar la configuración de Flask y dónde está el archivo real")

else:
    print("  ✓ El servidor SÍ está sirviendo el archivo correcto")
    print("  Los cambios ESTÁN presentes en el servidor")

# 5. Guardar HTML del servidor para análisis
print("\n[5] Guardando HTML del servidor para análisis...")
with open("html_servidor_actual.html", "w", encoding="utf-8") as f:
    f.write(html_servidor)
print("  ✓ Guardado en: html_servidor_actual.html")

print("\n" + "=" * 100)
