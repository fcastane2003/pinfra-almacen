#!/usr/bin/env python3
"""
AUDITORÍA ACTIVA - Entrar al sistema y validar cada módulo
"""

import requests
import re
import json
from pathlib import Path

# Configuración
BASE_URL = "http://127.0.0.1:5000"
LOGIN_DATA = {"username": "admin", "password": "admin123"}


def login():
    """Hacer login y obtener token"""
    print("=" * 70)
    print("1. HACIENDO LOGIN...")
    print("=" * 70)

    r = requests.post(f"{BASE_URL}/api/auth/login", json=LOGIN_DATA, timeout=5)
    if r.status_code != 200:
        print(f"✗ Error en login: {r.status_code}")
        return None

    token = r.json().get("access_token")
    print(f"✓ Login exitoso - Token obtenido\n")
    return token


def check_page(token, url_path, page_name):
    """Verificar CSS en una página específica"""
    print(f"\n{'='*70}")
    print(f"VERIFICANDO: {page_name}")
    print(f"URL: {url_path}")
    print(f"{'='*70}")

    headers = {"Authorization": f"Bearer {token}"}
    r = requests.get(f"{BASE_URL}{url_path}", headers=headers, timeout=5)

    if r.status_code != 200:
        print(f"✗ Error {r.status_code}")
        return

    html = r.text

    # Extraer CSS links
    print("\nCSS CARGADOS:")
    css_pattern = r'href="([^"]*\.css[^"]*)"\s+rel'
    css_files = re.findall(css_pattern, html)

    for css in css_files:
        # Limpiar URL
        if "{{" in css:  # URL no renderizada
            print(f"  ⚠ NO RENDERIZADO: {css}")
        else:
            print(f"  ✓ {css}")

    # Buscar qué versiones tiene
    print(f"\nVERSIONES DETECTADAS:")
    versions = re.findall(r"\?v=([0-9.]+)", html)
    unique_versions = set(versions)
    for v in sorted(unique_versions):
        count = versions.count(v)
        print(f"  v={v}: {count} referencias")

    # Buscar colores en CSS
    print(f"\nCOLORES EN HTML:")
    color_003366 = html.count("#003366")
    color_0066CC = html.count("#0066CC")
    color_gray = len(re.findall(r"#f[0-9a-f]{5}|#[789a][0-9a-f]{5}", html, re.I))

    print(f"  #003366 (azul oscuro): {color_003366}")
    print(f"  #0066CC (azul medio): {color_0066CC}")
    print(f"  Grises/colores claros: {color_gray}")

    # Buscar problemas
    print(f"\nANÁLISIS DE PROBLEMAS:")

    if "visibility-fix.css" in html:
        print(f"  ⚠ visibility-fix.css PRESENTE (debería estar removido)")
    else:
        print(f"  ✓ visibility-fix.css NO presente")

    if "style.css" in html:
        print(f"  ✓ style.css PRESENTE")
        # Buscar versión
        style_version = re.search(r"style\.css\?v=([0-9.]+)", html)
        if style_version:
            print(f"    Versión: {style_version.group(1)}")

    if "force-colors.css" in html:
        print(f"  ✓ force-colors.css PRESENTE")
        force_version = re.search(r"force-colors\.css\?v=([0-9.]+)", html)
        if force_version:
            print(f"    Versión: {force_version.group(1)}")
    else:
        print(f"  ✗ force-colors.css NO PRESENTE")

    # Buscar gradientes viejos
    if "#667eea" in html or "#764ba2" in html or "#a8c5dd" in html:
        print(f"  ✗ GRADIENTES VIEJOS DETECTADOS en HTML")

    # Guardar HTML para análisis posterior
    filename = f"/tmp/{page_name.replace(' ', '_')}.html"
    Path(filename).write_text(html)
    print(f"\n✓ HTML guardado en {filename}")

    return html


def main():
    print("\n" + "█" * 70)
    print("█" + " " * 68 + "█")
    print("█" + "  AUDITORÍA ACTIVA DEL SISTEMA - VALIDACIÓN DE CSS".center(68) + "█")
    print("█" + " " * 68 + "█")
    print("█" * 70 + "\n")

    # Login
    token = login()
    if not token:
        print("✗ No se pudo hacer login")
        return

    # Páginas a verificar
    pages = [
        ("/", "HOME / LANDING"),
        ("/login", "LOGIN PAGE"),
        ("/dashboard", "DASHBOARD"),
        ("/inventario", "INVENTARIO"),
        ("/compras", "COMPRAS"),
        ("/requisiciones", "REQUISICIONES"),
        ("/reportes", "REPORTES"),
    ]

    results = {}
    for url, name in pages:
        try:
            html = check_page(token, url, name)
            results[name] = {"url": url, "status": "OK" if html else "ERROR"}
        except Exception as e:
            print(f"✗ Error: {e}")
            results[name] = {"url": url, "status": f"ERROR: {e}"}

    # Resumen final
    print("\n" + "=" * 70)
    print("RESUMEN FINAL")
    print("=" * 70)

    for page, result in results.items():
        status_symbol = "✓" if result["status"] == "OK" else "✗"
        print(f"{status_symbol} {page:30} - {result['status']}")

    print("\n" + "=" * 70)
    print("CONCLUSIÓN")
    print("=" * 70)
    print(
        """
Los archivos HTML han sido guardados en /tmp/ para análisis detallado.

PRÓXIMOS PASOS:
1. Revisar si el CSS está siendo servido correctamente (v=5.0)
2. Verificar si hay conflictos de rutas estáticas
3. Buscar si hay templates alternativos cargando CSS viejos
4. Verificar si el navegador tiene caché persistente
"""
    )


if __name__ == "__main__":
    main()
