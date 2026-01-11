#!/usr/bin/env python3
"""
VALIDACIÓN COMPLETA DE COLORES - SISTEMA PINFRA
Verifica: archivos CSS, HTML, versiones, contenido de estilos
"""

import os
import requests
import json
import re
from pathlib import Path


def check_files_exist():
    """Verificar que todos los archivos CSS existen"""
    print("=" * 60)
    print("1. VERIFICANDO EXISTENCIA DE ARCHIVOS CSS")
    print("=" * 60)

    base_path = Path("c:/Users/francisco.castaneda/almacen-pinfra/static/css")
    required_files = [
        "master-colors.css",
        "pinfra-branding.css",
        "dashboard-branding.css",
        "corporate.css",
        "modulos-branding.css",
        "modales.css",
        "pwa-mobile.css",
        "visibility-fix.css",
        "force-colors.css",
    ]

    for file in required_files:
        path = base_path / file
        if path.exists():
            size = path.stat().st_size
            print(f"✓ {file:30} ({size:,} bytes)")
        else:
            print(f"✗ {file:30} - NO EXISTE")

    return True


def check_css_content():
    """Verificar contenido de CSS - buscar colores"""
    print("\n" + "=" * 60)
    print("2. VERIFICANDO CONTENIDO DE COLORES EN CSS")
    print("=" * 60)

    css_files = {
        "master-colors.css": ["#003366", "#0066CC", "--color-primary"],
        "pinfra-branding.css": ["#003366", "#0066CC"],
        "dashboard-branding.css": ["#003366"],
        "force-colors.css": ["!important", "#003366", "#0066CC"],
    }

    base_path = Path("c:/Users/francisco.castaneda/almacen-pinfra/static/css")

    for file, search_terms in css_files.items():
        path = base_path / file
        if path.exists():
            content = path.read_text()
            found = []
            for term in search_terms:
                if term in content:
                    found.append(term)

            status = "✓" if len(found) == len(search_terms) else "⚠"
            print(f"{status} {file:30} - Encontrado: {', '.join(found)}")
        else:
            print(f"✗ {file:30} - No existe")

    return True


def check_html_references():
    """Verificar que base.html hace referencias correctas"""
    print("\n" + "=" * 60)
    print("3. VERIFICANDO REFERENCIAS EN base.html")
    print("=" * 60)

    html_path = Path("c:/Users/francisco.castaneda/almacen-pinfra/templates/base.html")
    if html_path.exists():
        content = html_path.read_text()

        # Buscar todas las referencias CSS
        css_refs = re.findall(
            r"href=\"{{ url_for\('static', filename='css/([^']+)'\) }}([^\"]*)", content
        )

        print(f"Total de archivos CSS referenciados: {len(css_refs)}")
        for file, version in css_refs:
            print(f"  ✓ {file:30} {version}")

        # Verificar force-colors
        if "force-colors.css" in content:
            print(f"\n✓ force-colors.css ESTÁ referenciado en base.html")
        else:
            print(f"\n✗ force-colors.css NO ESTÁ en base.html")

    return True


def check_server_response():
    """Verificar qué el servidor está devolviendo"""
    print("\n" + "=" * 60)
    print("4. VERIFICANDO HTML SERVIDO POR FLASK")
    print("=" * 60)

    try:
        # Login
        login_data = {"username": "admin", "password": "admin123"}
        r = requests.post(
            "http://127.0.0.1:5000/api/auth/login", json=login_data, timeout=5
        )

        if r.status_code != 200:
            print(f"✗ Error en login: {r.status_code}")
            return False

        token = r.json().get("access_token")
        if not token:
            print("✗ No se obtuvo token")
            return False

        # Obtener página
        headers = {"Authorization": f"Bearer {token}"}
        r2 = requests.get(
            "http://127.0.0.1:5000/inventario", headers=headers, timeout=5
        )
        html = r2.text

        print(f"Status: {r2.status_code}")
        print(f"HTML Size: {len(html):,} bytes")

        # Buscar CSS en HTML
        css_refs = re.findall(r'css/([^"\s?]+)(\?v=[0-9.]+)?', html)
        unique_css = sorted(set([f[0] for f in css_refs]))

        print(f"\nArchivos CSS en HTML servido ({len(unique_css)} únicos):")
        for css_file in unique_css:
            if any(
                x in css_file
                for x in ["master", "branding", "corporate", "visibility", "force"]
            ):
                # Buscar versión
                versions = re.findall(rf"{css_file}(\?v=[0-9.]+)", html)
                version = versions[0] if versions else "(sin versión)"
                print(f"  ✓ {css_file:30} {version}")

        # Verificar force-colors
        if "force-colors.css" in html:
            print(f"\n✓ force-colors.css ESTÁ en HTML servido")
            # Buscar la línea exacta
            for line in html.split("\n"):
                if "force-colors.css" in line:
                    print(f"  Línea: {line.strip()[:80]}")
        else:
            print(f"\n✗ force-colors.css NO ESTÁ en HTML servido")

        # Contar líneas de colores principales
        color_lines = html.count("#003366") + html.count("#0066CC")
        print(f"\nOcurrencias de colores corporativos en HTML: {color_lines}")

        return True

    except Exception as e:
        print(f"✗ Error: {e}")
        return False


def main():
    print("\n" + "=" * 60)
    print("VALIDACION COMPLETA - COLORES PINFRA")
    print("=" * 60 + "\n")

    try:
        check_files_exist()
        check_css_content()
        check_html_references()
        check_server_response()

        print("\n" + "=" * 60)
        print("✓ VALIDACIÓN COMPLETADA")
        print("=" * 60)

    except Exception as e:
        print(f"\n✗ Error durante validación: {e}")


if __name__ == "__main__":
    main()
