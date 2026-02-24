#!/usr/bin/env python3
"""
Script para verificar problemas de CSS/Visibilidad del campo de búsqueda
"""

import re

# Leer el archivo HTML
with open(r"templates\modules\requisiciones.html", "r", encoding="utf-8") as f:
    html_content = f.read()

# Leer el archivo CSS
with open(r"static\css\requisiciones.css", "r", encoding="utf-8") as f:
    css_content = f.read()

print("=" * 80)
print("VERIFICACIÓN DE VISIBILIDAD DEL CAMPO DE BÚSQUEDA")
print("=" * 80)

# 1. Verificar si el HTML tiene el campo
if "campoBusquedaRequisicion" in html_content:
    print("\n✓ Campo de búsqueda existe en HTML")
    # Buscar la línea completa
    lines = html_content.split("\n")
    for i, line in enumerate(lines):
        if "campoBusquedaRequisicion" in line:
            print(f"  Línea {i+1}: {line.strip()}")
else:
    print("\n✗ Campo de búsqueda NO existe en HTML")

# 2. Verificar si hay reglas CSS que oculten elementos
print("\n" + "=" * 80)
print("BUSCANDO REGLAS CSS QUE OCULTEN ELEMENTOS")
print("=" * 80)

problemas_css = [
    ("display: none", "display: none"),
    ("visibility: hidden", "visibility: hidden"),
    ("opacity: 0", "opacity: 0"),
    ("height: 0", "altura 0"),
    ("width: 0", "ancho 0"),
    ("hidden", "clase hidden"),
    ("d-none", "clase Bootstrap d-none (display: none)"),
    ("invisible", "clase invisible"),
]

for pattern, description in problemas_css:
    if pattern.lower() in css_content.lower():
        matches = [
            line for line in css_content.split("\n") if pattern.lower() in line.lower()
        ]
        print(f"\n⚠  Encontrado: {description}")
        for match in matches[:3]:  # Mostrar solo las primeras 3
            print(f"   {match.strip()}")

# 3. Verificar Bootstrap input-group
print("\n" + "=" * 80)
print("VERIFICANDO ESTRUCTURA BOOTSTRAP")
print("=" * 80)

if "input-group" in html_content:
    print("\n✓ Estructura input-group presente")
    # Buscar el context del input-group
    input_group_pattern = r'<div class="input-group".*?</div>'
    matches = re.findall(input_group_pattern, html_content, re.DOTALL)
    if matches:
        print(f"  Encontradas {len(matches)} instancias de input-group")
else:
    print("\n✗ Estructura input-group NO encontrada")

# 4. Verificar si hay card-header
if "card-header" in html_content:
    print("\n✓ card-header presente (donde debe estar el search bar)")
else:
    print("\n✗ card-header NO encontrado")

# 5. Verificar si el CSS tiene estilos para card-header
if "card-header" in css_content:
    print("\n✓ CSS para card-header definido")
    card_header_lines = [l for l in css_content.split("\n") if "card-header" in l]
    for line in card_header_lines[:5]:
        print(f"   {line.strip()}")
else:
    print("\n✗ CSS para card-header NO definido")

# 6. Verificar si el CSS tiene estilos para input-group
if "input-group" in css_content:
    print("\n✓ CSS para input-group definido")
else:
    print("\n⚠  CSS para input-group NO definido (usará estilos Bootstrap)")

# 7. Verificar versiones de archivos
print("\n" + "=" * 80)
print("VERIFICANDO VERSIONES DE ARCHIVOS")
print("=" * 80)

# CSS version
if "requisiciones.css" in html_content:
    css_version_match = re.search(r"requisiciones\.css\?v=([\d.]+)", html_content)
    if css_version_match:
        print(f"\n✓ Versión CSS: {css_version_match.group(1)}")
    else:
        print("\n✗ Versión CSS: NO ESPECIFICADA (puede ser cacheado)")

# JS version
if "requisiciones.js" in html_content:
    js_version_match = re.search(r"requisiciones\.js\?v=([\d.]+)", html_content)
    if js_version_match:
        print(f"✓ Versión JS: {js_version_match.group(1)}")
    else:
        print("✗ Versión JS: NO ESPECIFICADA (puede ser cacheado)")

print("\n" + "=" * 80)
print("RESUMEN")
print("=" * 80)
print(
    """
El campo campoBusquedaRequisicion está en HTML y Bootstrap input-group debería 
mostrarlo. Si no aparece visualmente, las causas más probables son:

1. CSS está ocultando el elemento (visibility, display, height, etc)
2. JavaScript está modificando el DOM después de cargar
3. El navegador está en modo "reader" o extensión está bloqueando
4. Conflicto de z-index o overlay está cubriendo el elemento
5. Problema con orden de ejecución de scripts

"""
)
