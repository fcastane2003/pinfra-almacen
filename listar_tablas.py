#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para listar todas las tablas en la base de datos
"""

import sqlite3
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

DB_PATH = "instance/almacen_pinfra.db"

try:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    print("\n" + "=" * 80)
    print("TABLAS EN LA BASE DE DATOS")
    print("=" * 80 + "\n")

    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
    tablas = cursor.fetchall()

    for tabla in tablas:
        print(f"  - {tabla[0]}")

    print()

    # Buscar tabla de permisos
    if not any(
        "privilegio" in t[0].lower() or "permiso" in t[0].lower() for t in tablas
    ):
        print("[!] NO SE ENCONTRÓ TABLA DE PERMISOS")
        print("\nBuscando en el esquema módulos...")

        # Intentar con modulos
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%modul%' ORDER BY name"
        )
        tablas_modulos = cursor.fetchall()
        for tabla in tablas_modulos:
            print(f"  - Encontrada: {tabla[0]}")

    conn.close()

except Exception as e:
    print(f"[ERROR] {str(e)}")
    import traceback

    traceback.print_exc()
