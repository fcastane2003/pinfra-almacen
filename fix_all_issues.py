#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# Leer el archivo línea por línea
with open("static/js/reportes.js", "r", encoding="utf-8") as f:
    lines = f.readlines()

# Buscar y reemplazar las líneas problemáticas
changes_made = 0

for i, line in enumerate(lines):
    # Línea 295: contiene 'í"rdenes de Compra'
    if i == 294:  # Línea 295 (0-indexed)
        if "titulo = '" in line and "rdenes de Compra" in line:
            # Reemplazar toda la línea
            lines[i] = "            titulo = 'Órdenes de Compra';\n"
            print(f"[OK] Línea {i+1} corregida")
            changes_made += 1

    # Línea 599: también contiene 'í"rdenes de Compra'
    if i == 598:  # Línea 599
        if "fas fa-shopping-cart" in line and "rdenes de Compra" in line:
            # Extraer el resto de la línea y reemplazar
            lines[i] = line.replace('í"rdenes de Compra', "Órdenes de Compra")
            print(f"[OK] Línea {i+1} corregida")
            changes_made += 1

# Buscar todas las líneas con problemas de ortografía
for i, line in enumerate(lines):
    if "rdenes" in line and "í" not in line.encode("latin1", errors="ignore").decode(
        "latin1"
    ):
        # Tiene 'rdenes' pero no es í"rdenes
        original = line
        # Reemplazar patrones conocidos
        line = line.replace("NÂº", "Nº")
        if line != original:
            lines[i] = line
            print(f"[OK] Línea {i+1}: Corregido NÂº → Nº")
            changes_made += 1

# Escribir el archivo actualizado
if changes_made > 0:
    with open("static/js/reportes.js", "w", encoding="utf-8") as f:
        f.writelines(lines)
    print(f"\n[COMPLETADO] {changes_made} líneas corregidas")
else:
    print("[!] No se realizaron cambios")

# Verificar la línea 295
with open("static/js/reportes.js", "r", encoding="utf-8") as f:
    lines = f.readlines()
    print(f"\nVerificación - Línea 295: {repr(lines[294])}")
    print(f"Verificación - Línea 599: {repr(lines[598])}")
