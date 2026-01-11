#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Detectar caracteres de control especificos
"""

files_to_check = [
    "./src/routes/reportes.py",
    "./static/js/reportes-avanzado.js",
    "./static/js/reportes.js",
]

for file_path in files_to_check:
    print("\nAnalizando: {}".format(file_path))

    with open(file_path, "rb") as f:
        content = f.read()

    # Buscar patrones de caracteres de control
    control_chars = []
    for i, byte in enumerate(content):
        if byte < 32 and byte not in [
            9,
            10,
            13,
        ]:  # control chars except tab, newline, cr
            control_chars.append((i, byte, hex(byte)))

    if control_chars:
        print("  Encontrados {} caracteres de control:".format(len(control_chars)))
        # Mostrar los primeros 10
        for pos, byte, hex_val in control_chars[:10]:
            context_start = max(0, pos - 20)
            context_end = min(len(content), pos + 20)
            context = content[context_start:context_end]
            print("    Pos {}: byte {} ({})".format(pos, byte, hex_val))
    else:
        print("  Sin caracteres de control")
