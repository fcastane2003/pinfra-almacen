#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Auditoria completa de codificacion y caracteres unicode
Detecta problemas de BOM, UTF-16, caracteres corruptos
"""

import os
import sys
import re


def check_encoding(file_path):
    """Verificar codificacion de archivo"""
    try:
        with open(file_path, "rb") as f:
            bytes_data = f.read(4)

        if not bytes_data:
            return "EMPTY", None, None

        # Detectar BOM
        if bytes_data.startswith(b"\xef\xbb\xbf"):
            return "UTF-8-BOM", "UTF-8 con BOM (EF BB BF)", True
        elif bytes_data.startswith(b"\xff\xfe"):
            return "UTF-16-LE", "UTF-16 Little Endian (FF FE)", True
        elif bytes_data.startswith(b"\xfe\xff"):
            return "UTF-16-BE", "UTF-16 Big Endian (FE FF)", True
        else:
            return "UTF-8-CLEAN", "UTF-8 sin BOM", False
    except Exception as e:
        return "ERROR", str(e), None


def check_unicode_issues(file_path):
    """Verificar caracteres unicode corruptos"""
    try:
        with open(file_path, "r", encoding="utf-8", errors="replace") as f:
            content = f.read()

        issues = []

        # Buscar caracteres de control (null bytes)
        if "\x00" in content:
            issues.append("Contiene null bytes")

        # Buscar caracteres de control invisibles
        control_chars = re.findall(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]", content)
        if control_chars:
            issues.append(
                f"Contiene caracteres de control: {len(control_chars)} encontrados"
            )

        # Buscar caracteres unicode alto sospechosos
        high_unicode = re.findall(r"[\ud800-\udfff]", content)
        if high_unicode:
            issues.append(f"Contiene surrogates invalidos: {len(high_unicode)}")

        return issues
    except Exception as e:
        return [f"Error al leer: {e}"]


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
        "site-packages",
    }

    print("\n" + "=" * 80)
    print("AUDITORIA COMPLETA DE CODIFICACION Y CARACTERES UNICODE")
    print("Sistema Almacen PINFRA v2.0")
    print("=" * 80 + "\n")

    stats = {
        "total": 0,
        "clean": 0,
        "with_bom": 0,
        "utf16": 0,
        "errors": 0,
        "unicode_issues": 0,
    }

    problematic_files = []
    unicode_issues = []

    for root, dirs, files in os.walk("."):
        dirs[:] = [d for d in dirs if d not in ignore_dirs]

        for file in files:
            if any(file.endswith(ext) for ext in extensions):
                file_path = os.path.join(root, file)
                stats["total"] += 1

                encoding_type, encoding_desc, has_issue = check_encoding(file_path)

                if encoding_type == "UTF-8-CLEAN":
                    stats["clean"] += 1
                elif encoding_type == "UTF-8-BOM":
                    stats["with_bom"] += 1
                    problematic_files.append((file_path, encoding_desc))
                elif encoding_type.startswith("UTF-16"):
                    stats["utf16"] += 1
                    problematic_files.append((file_path, encoding_desc))
                elif encoding_type == "ERROR":
                    stats["errors"] += 1
                    problematic_files.append((file_path, f"Error: {encoding_desc}"))

                # Verificar unicode issues
                unicode_probs = check_unicode_issues(file_path)
                if unicode_probs:
                    stats["unicode_issues"] += 1
                    unicode_issues.append((file_path, unicode_probs))

    # Mostrar resumen
    print("[RESUMEN GENERAL]")
    print("  Total archivos escaneados: {}".format(stats["total"]))
    print("  Archivos limpios (UTF-8 sin BOM): {}".format(stats["clean"]))
    print("  Archivos con UTF-8 BOM: {}".format(stats["with_bom"]))
    print("  Archivos con UTF-16: {}".format(stats["utf16"]))
    print("  Archivos con errores de lectura: {}".format(stats["errors"]))
    print("  Archivos con problemas unicode: {}".format(stats["unicode_issues"]))

    # Mostrar archivos problematicos
    if problematic_files:
        print("\n[ARCHIVOS CON PROBLEMAS DE CODIFICACION]")
        for file_path, issue in problematic_files:
            print("  [ISSUE] {}: {}".format(file_path, issue))

    # Mostrar problemas unicode
    if unicode_issues:
        print("\n[ARCHIVOS CON PROBLEMAS UNICODE]")
        for file_path, issues in unicode_issues:
            for issue in issues:
                print("  [UNICODE] {}: {}".format(file_path, issue))

    # Veredicto final
    print("\n[ESTADO FINAL]")
    if stats["with_bom"] == 0 and stats["utf16"] == 0 and stats["errors"] == 0:
        print("  [OK] Todos los archivos estan en UTF-8 limpio")
        if stats["unicode_issues"] == 0:
            print("  [OK] No se encontraron problemas unicode")
            print("  [OK] SISTEMA COMPLETAMENTE LIMPIO Y OPERATIVO")
        else:
            print(
                "  [WARNING] Se encontraron {} archivos con potenciales problemas unicode".format(
                    stats["unicode_issues"]
                )
            )
    else:
        print("  [WARNING] Aun hay archivos con problemas de codificacion")
        print("  [INFO] Ejecuta normalize_encoding.py para limpiar")

    print("\n" + "=" * 80 + "\n")

    return 0


if __name__ == "__main__":
    sys.exit(main())
