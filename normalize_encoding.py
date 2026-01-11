#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para normalizar codificacion de todos los archivos a UTF-8 sin BOM
"""

import os
import sys
from pathlib import Path


def normalize_file(file_path):
    """Normalizar archivo a UTF-8 sin BOM"""
    try:
        with open(file_path, "rb") as f:
            content = f.read()

        # Detectar y decodificar
        if content.startswith(b"\xef\xbb\xbf"):
            # UTF-8 con BOM
            text = content[3:].decode("utf-8")
        elif content.startswith(b"\xff\xfe"):
            # UTF-16 LE
            text = content.decode("utf-16")
        elif content.startswith(b"\xfe\xff"):
            # UTF-16 BE
            text = content.decode("utf-16")
        else:
            # UTF-8 sin BOM o ASCII
            text = content.decode("utf-8", errors="replace")

        # Escribir en UTF-8 limpio
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(text)

        return True, "OK"
    except Exception as e:
        return False, str(e)


def main():
    extensions = [
        ".py",
        ".json",
        ".yaml",
        ".yml",
        ".env",
        ".txt",
        ".md",
        ".html",
        ".js",
        ".css",
    ]
    ignore_dirs = {
        ".git",
        "__pycache__",
        "node_modules",
        ".venv",
        ".pytest_cache",
        "venv",
    }

    total = 0
    fixed = 0
    errors = []

    print("\n" + "=" * 80)
    print("NORMALIZANDO CODIFICACION A UTF-8 SIN BOM")
    print("=" * 80 + "\n")

    for root, dirs, files in os.walk("."):
        dirs[:] = [d for d in dirs if d not in ignore_dirs]

        for file in files:
            if any(file.endswith(ext) for ext in extensions):
                file_path = os.path.join(root, file)
                total += 1

                success, msg = normalize_file(file_path)
                if success:
                    fixed += 1
                    print("[OK] {}".format(file_path))
                else:
                    errors.append("{}: {}".format(file_path, msg))
                    print("[ERROR] {}: {}".format(file_path, msg))

    print("\n" + "=" * 80)
    print("RESUMEN:")
    print("  Total archivos procesados: {}".format(total))
    print("  Normalizados correctamente: {}".format(fixed))
    print("  Errores: {}".format(len(errors)))
    print("=" * 80 + "\n")

    if errors:
        print("ERRORES ENCONTRADOS:")
        for error in errors:
            print("  [ERROR] {}".format(error))

    return 0 if len(errors) == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
