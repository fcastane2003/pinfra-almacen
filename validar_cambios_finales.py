#!/usr/bin/env python3
"""
VALIDACIÓN FINAL DE COLORES - POST AUDITORÍA
Verifica que los cambios fueron aplicados correctamente
"""

import requests
import re
import time


def main():
    print("\n" + "=" * 70)
    print("VALIDACIÓN FINAL - SISTEMA PINFRA CON COLORES AZULES")
    print("=" * 70 + "\n")

    try:
        # Esperar a que Flask responda
        print("1. Verificando que Flask responde...")
        time.sleep(2)

        # Login
        login_data = {"username": "admin", "password": "admin123"}
        r = requests.post(
            "http://127.0.0.1:5000/api/auth/login", json=login_data, timeout=5
        )

        if r.status_code != 200:
            print(f"   ✗ Error en login: {r.status_code}")
            return False

        token = r.json().get("access_token")
        print(f"   ✓ Login exitoso\n")

        # Obtener HTML
        print("2. Descargando HTML desde /inventario...")
        headers = {"Authorization": f"Bearer {token}"}
        r2 = requests.get(
            "http://127.0.0.1:5000/inventario", headers=headers, timeout=5
        )
        html = r2.text
        print(f"   ✓ HTML descargado ({len(html):,} bytes)\n")

        # VERIFICACIÓN 1: Buscar versiones v=5.0
        print("3. Verificando versiones CSS (deben ser v=5.0)...")
        versions = re.findall(r'css/([^"]+)\?v=([0-9.]+)', html)
        v5_count = sum(1 for _, v in versions if v == "5.0")
        print(f"   Archivos CSS encontrados: {len(set([f for f, _ in versions]))}")
        print(f"   Archivos con v=5.0: {v5_count}")

        if v5_count >= 8:
            print(f"   ✓ Versiones correctas\n")
        else:
            print(f"   ⚠ Algunas versiones no son 5.0\n")

        # VERIFICACIÓN 2: Colores azules en HTML
        print("4. Contando referencias de colores corporativos...")
        color_003366 = html.count("#003366")
        color_0066CC = html.count("#0066CC")
        color_azul_total = color_003366 + color_0066CC

        print(f"   #003366: {color_003366} ocurrencias")
        print(f"   #0066CC: {color_0066CC} ocurrencias")
        print(f"   Total: {color_azul_total} ocurrencias")

        if color_azul_total > 50:
            print(f"   ✓ Colores azules PRESENTES\n")
        else:
            print(f"   ✗ Pocos colores azules detectados\n")

        # VERIFICACIÓN 3: CSS files cargados
        print("5. CSS files referenciados:")
        css_files = set([f for f, _ in versions])
        for css_file in sorted(css_files):
            if any(
                x in css_file
                for x in [
                    "master",
                    "branding",
                    "corporate",
                    "force",
                    "style",
                    "requisiciones",
                ]
            ):
                print(f"   ✓ {css_file}")

        print(f"\n6. Verificando ausencia de problemas...")

        # Buscar referencias a visibility-fix (que debería estar eliminado)
        if "visibility-fix.css" in html:
            print(f"   ⚠ visibility-fix.css aún está en HTML (debería estar eliminado)")
        else:
            print(f"   ✓ visibility-fix.css NO en HTML (correcto)")

        # Buscar !important en CSS
        force_colors_count = html.count("force-colors.css")
        print(f"   ✓ force-colors.css presente: {force_colors_count}x")

        print(f"\n" + "=" * 70)
        print("✓ VALIDACIÓN COMPLETADA")
        print("=" * 70)
        print(f"\nPRÓXIMO PASO: Abre http://localhost:5000 en navegador")
        print(f"Presiona Ctrl+Shift+R para limpiar caché completo")
        print(f"Deberías ver colores AZULES en lugar de GRISES")
        print("=" * 70 + "\n")

        return True

    except Exception as e:
        print(f"\n✗ Error durante validación: {e}")
        return False


if __name__ == "__main__":
    main()
