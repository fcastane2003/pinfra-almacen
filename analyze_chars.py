#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# Leer el archivo
with open("static/js/reportes.js", "r", encoding="utf-8") as f:
    lines = f.readlines()

# Mostrar línea 295 con caracteres en detalle
line295 = lines[294]
print(f"Línea 295: {repr(line295)}")
print(f"\nCaracteres individuales:")
for i, char in enumerate(line295):
    print(f"  {i}: {repr(char)} (ord={ord(char)}, hex={hex(ord(char))})")
    if i > 30:  # Mostrar solo los primeros 30 caracteres relevantes
        break
