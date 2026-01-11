#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Limpiar caracteres de control de archivos especificos
"""

import re

files_to_clean = [
    "./src/routes/reportes.py",
    "./static/js/reportes-avanzado.js",
    "./static/js/reportes.js",
]

for file_path in files_to_clean:
    try:
        with open(file_path, "r", encoding="utf-8", errors="replace") as f:
            content = f.read()

        # Remover TODOS los caracteres de control excepto tab, newline, carriage return
        # y espacios normales
        cleaned = ""
        for ch in content:
            code = ord(ch)
            # Keepnormal printable, newline (10), tab (9), carriage return (13)
            if code >= 32 or code in [9, 10, 13]:
                cleaned += ch

        with open(file_path, "w", encoding="utf-8") as f:
            f.write(cleaned)

        print("[OK] Limpiado: {}".format(file_path))
    except Exception as e:
        print("[ERROR] {}: {}".format(file_path, e))
