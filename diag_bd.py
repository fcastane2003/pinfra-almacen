#!/usr/bin/env python
# -*- coding: utf-8 -*-

import sqlite3
from pathlib import Path

print("\nESTADO DE BASES DE DATOS:")
print("-" * 80)

# Verificar actual
current_bd = Path("instance/almacen.db")

print(f"\nActual BD:")
print(f"  Existe: {current_bd.exists()}")
if current_bd.exists():
    print(f"  Tamaño: {current_bd.stat().st_size} bytes")

    try:
        conn = sqlite3.connect(current_bd)
        cursor = conn.cursor()
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;"
        )
        tables = cursor.fetchall()
        print(f"  Tablas: {len(tables)}")

        for table in tables[:20]:
            t = table[0]
            cursor.execute(f"SELECT COUNT(*) FROM {t};")
            count = cursor.fetchone()[0]
            print(f"    • {t}: {count} registros")

        conn.close()
    except Exception as e:
        print(f"  Error: {e}")

# Buscar archivos SQL
print(f"\n\nARCHIVOS SQL:")
print("-" * 80)

sql_files = list(Path(".").glob("*.sql"))
if sql_files:
    for sql_file in sql_files:
        print(f"  ✓ {sql_file.name} ({sql_file.stat().st_size} bytes)")
else:
    print("  (ninguno encontrado)")

# Buscar scripts de setup
print(f"\n\nSCRIPTS DE SETUP:")
print("-" * 80)

py_files = (
    list(Path(".").glob("*setup*.py"))
    + list(Path(".").glob("*init*.py"))
    + list(Path(".").glob("generate_*.py"))
)
if py_files:
    for py_file in sorted(py_files)[:15]:
        print(f"  ✓ {py_file.name}")
else:
    print("  (ninguno encontrado)")
