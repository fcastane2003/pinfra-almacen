#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# Leer el archivo
with open("static/js/reportes.js", "r", encoding="utf-8") as f:
    content = f.read()

print(f"Tamaño original: {len(content)}")

# Los caracteres problemáticos son:
#  í (0xed) seguido de " (0x201c - comilla inteligente)
# Vamos a reemplazarlos por Ó

# Primer reemplazo: í" → Ó
content = content.replace('í"', "Ó")

# También reemplazar cualquier NÂº restante si lo hay
content = content.replace("NÂº", "Nº")

print(f"Tamaño nuevo: {len(content)}")

# Escribir el archivo
with open("static/js/reportes.js", "w", encoding="utf-8") as f:
    f.write(content)

print("[OK] Archivo actualizado exitosamente")

# Verificar los cambios
with open("static/js/reportes.js", "r", encoding="utf-8") as f:
    lines = f.readlines()

print(f"Línea 295 después: {repr(lines[294])}")
