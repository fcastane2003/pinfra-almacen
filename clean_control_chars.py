#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para limpiar caracteres de control invisible
"""

import sys
import os

files_to_clean = [
    "./src/routes/reportes.py",
    "./static/js/reportes-avanzado.js",
    "./static/js/reportes.js",
]

print("\nLimpiando caracteres de control invisibles...\n")

for file_path in files_to_clean:
    try:
        with open(file_path, "r", encoding="utf-8", errors="replace") as f:
            content = f.read()

        # Remover caracteres de control (excepto saltos de linea, tabs, espacios normales)
        cleaned = "".join(ch for ch in content if ord(ch) >= 32 or ch in "\n\r\t")

        with open(file_path, "w", encoding="utf-8") as f:
            f.write(cleaned)

        print("[OK] Limpiado: {}".format(file_path))
    except Exception as e:
        print("[ERROR] {}: {}".format(file_path, e))

print("\nFinalizado.\n")
