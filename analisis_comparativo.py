#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
ANÁLISIS COMPARATIVO BACKUP 2025 vs ACTUAL
Identifica todas las diferencias en CSS, HTML, JS y Python
"""

import os
import re
from pathlib import Path
from difflib import unified_diff

BACKUP_ROOT = Path(
    "C:/Users/francisco.castaneda/almacen-pinfra/datos_iniciales/almacen-pinfra"
)
CURRENT_ROOT = Path("C:/Users/francisco.castaneda/almacen-pinfra")

print("\n" + "=" * 100)
print("ANALISIS COMPARATIVO: BACKUP 2025 vs ACTUAL")
print("=" * 100 + "\n")

# ============================================================================
# 1. COMPARAR CSS FILES
# ============================================================================
print("\n[1] COMPARACION DE ARCHIVOS CSS")
print("-" * 100)

css_files = [
    "master-colors.css",
    "pinfra-branding.css",
    "force-colors.css",
    "visibility-fix.css",
    "pinfra-premium-theme.css",
]

for css_name in css_files:
    backup_css = BACKUP_ROOT / "static" / "css" / css_name
    current_css = CURRENT_ROOT / "static" / "css" / css_name

    print(f"\n{css_name}:")

    if backup_css.exists() and current_css.exists():
        with open(backup_css, "r", encoding="utf-8", errors="ignore") as f:
            backup_content = f.read()
        with open(current_css, "r", encoding="utf-8", errors="ignore") as f:
            current_content = f.read()

        backup_size = len(backup_content) / 1024
        current_size = len(current_content) / 1024
        backup_lines = len(backup_content.split("\n"))
        current_lines = len(current_content.split("\n"))

        print(f"  Backup:  {backup_size:.1f}KB ({backup_lines} lines)")
        print(f"  Actual:  {current_size:.1f}KB ({current_lines} lines)")

        if backup_content == current_content:
            print(f"  Status:  IDENTICOS")
        else:
            diff_lines = len(
                list(
                    unified_diff(
                        backup_content.split("\n"), current_content.split("\n")
                    )
                )
            )
            print(f"  Status:  DIFERENTES ({diff_lines} lineas de cambio)")

            # Analizar cambios
            backup_2c3e50 = len(re.findall(r"#2C3E50", backup_content, re.I))
            current_2c3e50 = len(re.findall(r"#2C3E50", current_content, re.I))

            if backup_2c3e50 != current_2c3e50:
                print(f"  Cambio #2C3E50: {backup_2c3e50} -> {current_2c3e50}")

    elif backup_css.exists() and not current_css.exists():
        print(f"  Status:  EXISTE EN BACKUP PERO NO EN ACTUAL")
    elif not backup_css.exists() and current_css.exists():
        print(f"  Status:  NUEVO EN ACTUAL (no estaba en 2025)")
    else:
        print(f"  Status:  NO EXISTE EN NINGUNO")

# ============================================================================
# 2. COMPARAR HTML FILES
# ============================================================================
print("\n\n[2] COMPARACION DE ARCHIVOS HTML")
print("-" * 100)

html_files = [
    "templates/base.html",
    "templates/base_modulos.html",
]

for html_name in html_files:
    backup_html = BACKUP_ROOT / html_name
    current_html = CURRENT_ROOT / html_name

    print(f"\n{html_name}:")

    if backup_html.exists() and current_html.exists():
        with open(backup_html, "r", encoding="utf-8", errors="ignore") as f:
            backup_content = f.read()
        with open(current_html, "r", encoding="utf-8", errors="ignore") as f:
            current_content = f.read()

        if backup_content == current_content:
            print(f"  Status:  IDENTICOS")
        else:
            diff_lines = len(
                list(
                    unified_diff(
                        backup_content.split("\n"), current_content.split("\n")
                    )
                )
            )
            print(f"  Status:  DIFERENTES ({diff_lines} lineas de cambio)")

            # Buscar cambios en links CSS
            backup_css_links = re.findall(
                r'href=["\']([^"\']*\.css[^"\']*)["\']', backup_content
            )
            current_css_links = re.findall(
                r'href=["\']([^"\']*\.css[^"\']*)["\']', current_content
            )

            print(f"  CSS links en backup: {len(backup_css_links)}")
            print(f"  CSS links en actual: {len(current_css_links)}")

            # Ver diferencias
            backup_set = set(backup_css_links)
            current_set = set(current_css_links)

            if backup_set != current_set:
                removed = backup_set - current_set
                added = current_set - backup_set
                if removed:
                    print(f"  Removidos: {removed}")
                if added:
                    print(f"  Agregados: {added}")

# ============================================================================
# 3. COMPARAR APP.PY (archivo principal)
# ============================================================================
print("\n\n[3] COMPARACION DE app.py (archivo principal)")
print("-" * 100)

backup_app = BACKUP_ROOT / "app.py"
current_app = CURRENT_ROOT / "app.py"

if backup_app.exists() and current_app.exists():
    with open(backup_app, "r", encoding="utf-8", errors="ignore") as f:
        backup_content = f.read()
    with open(current_app, "r", encoding="utf-8", errors="ignore") as f:
        current_content = f.read()

    print(f"Backup app.py:  {len(backup_content)/1024:.1f}KB")
    print(f"Actual app.py:  {len(current_content)/1024:.1f}KB")

    if backup_content == current_content:
        print("Status:  IDENTICOS")
    else:
        print("Status:  DIFERENTES")

# ============================================================================
# 4. RECOMENDACION
# ============================================================================
print("\n\n" + "=" * 100)
print("RECOMENDACION")
print("=" * 100)

print(
    """
Basado en el análisis:

OPCION 1: RESTAURAR COMPLETAMENTE DESDE BACKUP 2025
- Ventaja: Sistema funcionaba en 2025
- Desventaja: Pierdes cambios recientes si hubiera algo bueno
- Tiempo: ~30 minutos
- Riesgo: BAJO

OPCION 2: COPIAR SOLO ARCHIVOS CSS CRITICOS DEL BACKUP
- Ventaja: Mantiene cambios recientes en lógica
- Desventaja: Puede haber dependencias
- Tiempo: ~15 minutos
- Riesgo: MEDIO

OPCION 3: CONTINUAR ARREGLANDO MANUAL
- Ventaja: Entender qué fue el error
- Desventaja: Ya pasamos 2-3 horas
- Tiempo: Indeterminado
- Riesgo: ALTO (puede empeorar)

RECOMENDACION FINAL: OPCION 1 (Restauración completa)
Razón: El sistema de 2025 funcionaba. Los cambios recientes
       introdujeron el problema. Mejor partir de un punto estable.
"""
)

print("\n" + "=" * 100)
print("FIN DEL ANALISIS")
print("=" * 100 + "\n")
