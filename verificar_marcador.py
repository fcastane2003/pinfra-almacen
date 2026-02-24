#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Verificar si Flask está sirviendo el template actualizado
"""

import requests
import re

print("=" * 100)
print("VERIFICACIÓN: ¿Flask está sirviendo el template actualizado?")
print("=" * 100)

# Intentar acceder sin autenticación
print("\n[1] Intentando acceder a /inventario sin autenticación...")
try:
    resp = requests.get(
        "http://localhost:5000/inventario", timeout=5, allow_redirects=False
    )
    print(f"  Status: {resp.status_code}")

    if resp.status_code == 401:
        print("  ✗ Requiere autenticación (401)")
    elif resp.status_code == 302:
        print("  ✓ Redirección a login detectada (302)")
        print(f"  Location: {resp.headers.get('Location', 'N/A')}")
    elif resp.status_code == 200:
        print("  ✓ HTML obtenido sin autenticación")
        html_content = resp.text
    else:
        print(f"  Código desconocido: {resp.status_code}")
        html_content = resp.text

except Exception as e:
    print(f"  ✗ Error: {e}")
    exit(1)

# Buscar en el HTML
if "html_content" in locals():
    print("\n[2] Buscando marcadores en el HTML...")

    if "MARCADOR_VERIFICACION_21_ENERO_2026_v5_BUSQUEDA_ACTIVA" in html_content:
        print("  ✓✓✓ MARCADOR ENCONTRADO")
        print("  → Flask ESTÁ sirviendo el archivo ACTUALIZADO")
        print("  → Los cambios ESTÁN en el servidor")
        print("  → El problema es DEFINITIVAMENTE del navegador")
    else:
        print("  ✗ MARCADOR NO ENCONTRADO")
        print("  → Flask NO está sirviendo el archivo actualizado")
        print("  → Los cambios NO llegan al navegador")
        print("  → Necesitamos revisar la configuración de Flask")

        # Buscar otros marcadores
        print("\n[3] Buscando otros patrones...")

        if 'id="campoBusqueda"' in html_content:
            print("  ✓ Campo búsqueda SÍ encontrado")
        else:
            print("  ✗ Campo búsqueda NO encontrado")

        if "?v=5.0" in html_content:
            print("  ✓ Versión v5.0 SÍ encontrada")
        else:
            print("  ✗ Versión v5.0 NO encontrada")
            print("    Posiblemente versión vieja: v4.1 o anterior")

print("\n" + "=" * 100)
