#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# Leer el archivo
with open("static/js/reportes.js", "r", encoding="utf-8") as f:
    lines = f.readlines()

# Mostrar línea 295
print(f"Línea 295 antes: {repr(lines[294])}")

# Buscar y reemplazar
modified = False
for i, line in enumerate(lines):
    if "rdenes de Compra" in line:
        # Este patrón contiene caracteres especiales que pueden ser problemáticos
        # Vamos a reemplazar carácter por carácter
        new_line = line.replace('í"rdenes', "Órdenes")
        if new_line != line:
            lines[i] = new_line
            modified = True
            print(f"Línea {i+1} modificada")
            print(f"  Antes: {repr(line)}")
            print(f"  Después: {repr(new_line)}")

# Escribir el archivo
if modified:
    with open("static/js/reportes.js", "w", encoding="utf-8") as f:
        f.writelines(lines)
    print("\n[OK] Archivo actualizado")
else:
    print("[!] No se realizaron cambios")
