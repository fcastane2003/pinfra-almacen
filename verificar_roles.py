#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para verificar roles en la base de datos
"""

import sqlite3
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

DB_PATH = "instance/almacen_pinfra.db"

try:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    print("\n" + "=" * 80)
    print("ROLES EN LA BASE DE DATOS")
    print("=" * 80 + "\n")

    cursor.execute("SELECT id, codigo, nombre, descripcion FROM roles")
    roles = cursor.fetchall()

    if not roles:
        print("[!] No hay roles registrados")
    else:
        for rol in roles:
            print(f"ID: {rol['id']}")
            print(f"  Código: {rol['codigo']}")
            print(f"  Nombre: {rol['nombre']}")
            print(f"  Descripción: {rol['descripcion']}")

            # Verificar permisos del rol
            cursor.execute(
                "SELECT COUNT(*) as count FROM rol_privilegios WHERE rol_id = ?",
                (rol["id"],),
            )
            permisos_count = cursor.fetchone()["count"]
            print(f"  Permisos actuales: {permisos_count}")
            print()

    conn.close()

except Exception as e:
    print(f"[ERROR] {str(e)}")
    import traceback

    traceback.print_exc()
