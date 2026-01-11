#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Verificador de Cambios CSS PINFRA Premium v6.0
Verifica que todos los archivos CSS han sido actualizados correctamente
"""

import os
import re


def check_file_colors(filepath, filename):
    """Verifica que un archivo CSS tiene los colores PINFRA correctos"""
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()

        # Colores PINFRA v6.0
        pinfra_colors = {
            "#1E3A5F": "Azul Profesional",
            "#2E5A8C": "Azul Corporativo",
            "#3B7FBD": "Azul Brillante",
            "#34495E": "Gris Elegante",
            "#F8F9FA": "Gris Suave",
            "#DCDDE1": "Gris Claro",
        }

        # Colores OLD que NO deben estar
        old_colors = {
            "#003366": "Azul OLD (Oscuro)",
            "#0066CC": "Azul OLD (Medio)",
            "#001a33": "Azul OLD (Muy Oscuro)",
            "#3399FF": "Azul OLD (Claro)",
        }

        print(f"\n{'='*70}")
        print(f"📄 {filename}")
        print(f"{'='*70}")

        # Buscar colores PINFRA
        found_pinfra = {}
        for color, name in pinfra_colors.items():
            count = content.count(color)
            if count > 0:
                found_pinfra[color] = count

        # Buscar colores OLD
        found_old = {}
        for color, name in old_colors.items():
            count = content.count(color)
            if count > 0:
                found_old[color] = count

        # Resultados
        if found_pinfra:
            print("\n✅ COLORES PINFRA ENCONTRADOS:")
            for color, count in found_pinfra.items():
                name = pinfra_colors[color]
                print(f"   {color} ({name}): {count} referencias")

        if found_old:
            print("\n⚠️  COLORES OLD ENCONTRADOS (DEBEN SER REMOVIDOS):")
            for color, count in found_old.items():
                name = old_colors[color]
                print(f"   {color} ({name}): {count} referencias")

        # Verificaciones específicas
        if filename == "force-colors.css":
            if "visibility-fix" not in content and ".dropdown-menu {" in content:
                print("\n✓ force-colors.css: Duplicados removidos correctamente")
            if "rgba(30, 58, 95" in content:
                print("✓ force-colors.css: Gradientes PINFRA presentes")

        if filename == "visibility-fix.css":
            # Verificar que NO fuerza gris a todo
            if (
                "p, span, small, strong" in content
                and "color: #2C3E50 !important;" in content
            ):
                print(
                    "\n⚠️  visibility-fix.css: AÚN está forzando gris a elementos globales"
                )
            else:
                print("\n✓ visibility-fix.css: No fuerza gris global (correcto)")

            if ".navbar *" in content and "color: white !important" in content:
                print("✓ visibility-fix.css: Contraste correcto en navbars")

        if filename in ["master-colors.css", "pinfra-branding.css"]:
            if (
                "var(--pinfra-primary): #1E3A5F" in content
                or "--pinfra-primary: #1E3A5F" in content
            ):
                print("\n✓ Variables CSS root actualizado a PINFRA v6.0")

        return bool(found_pinfra and not found_old)

    except Exception as e:
        print(f"\n❌ Error leyendo {filename}: {e}")
        return False


def main():
    """Ejecuta verificación completa de CSS"""
    print("\n" + "=" * 70)
    print("🔍 VERIFICADOR DE CSS PINFRA PREMIUM v6.0")
    print("=" * 70)

    css_dir = r"c:\Users\francisco.castaneda\almacen-pinfra\static\css"

    files_to_check = [
        "master-colors.css",
        "pinfra-branding.css",
        "force-colors.css",
        "visibility-fix.css",
    ]

    results = {}
    for filename in files_to_check:
        filepath = os.path.join(css_dir, filename)
        if os.path.exists(filepath):
            results[filename] = check_file_colors(filepath, filename)
        else:
            print(f"\n❌ No encontrado: {filename}")
            results[filename] = False

    # Resumen final
    print(f"\n{'='*70}")
    print("📊 RESUMEN FINAL")
    print(f"{'='*70}")

    for filename, status in results.items():
        symbol = "✅" if status else "⚠️"
        print(f"{symbol} {filename}: {'Correcto' if status else 'Requiere revisión'}")

    all_correct = all(results.values())

    if all_correct:
        print(f"\n{'='*70}")
        print("✨ ¡TODO CORRECTO! Los archivos CSS están listos para usar.")
        print("🚀 Reinicia Flask y verifica en http://localhost:5000")
        print(f"{'='*70}")
    else:
        print(f"\n{'='*70}")
        print("⚠️  Algunos archivos necesitan revisión. Revisa arriba.")
        print(f"{'='*70}")


if __name__ == "__main__":
    main()
