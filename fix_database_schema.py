#!/usr/bin/env python
"""
Corregir esquema de base de datos - Agregar columnas de encriptación
"""

import sqlite3
import os

DB_PATH = "instance/almacen_pinfra.db"


def fix_database():
    """Agregar columnas encriptadas faltantes"""

    if not os.path.exists(DB_PATH):
        print(f"[ERROR] Base de datos no encontrada: {DB_PATH}")
        return False

    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        # Verificar columnas actuales
        cursor.execute("PRAGMA table_info(usuarios)")
        columns = {row[1]: row[2] for row in cursor.fetchall()}

        print("[*] Columnas actuales en usuarios:")
        for col_name, col_type in columns.items():
            print(f"    - {col_name}: {col_type}")

        # Agregar columnas faltantes
        changes = 0

        if "email_encrypted" not in columns:
            print("\n[*] Agregando email_encrypted...")
            cursor.execute("ALTER TABLE usuarios ADD COLUMN email_encrypted TEXT")
            changes += 1
            print("[OK] email_encrypted agregada")

        if "telefono_encrypted" not in columns:
            print("[*] Agregando telefono_encrypted...")
            cursor.execute("ALTER TABLE usuarios ADD COLUMN telefono_encrypted TEXT")
            changes += 1
            print("[OK] telefono_encrypted agregada")

        if changes > 0:
            conn.commit()
            print(f"\n[OK] Base de datos actualizada - {changes} columnas agregadas")
        else:
            print("\n[OK] Base de datos ya tiene todas las columnas requeridas")

        # Verificar nuevamente
        cursor.execute("PRAGMA table_info(usuarios)")
        columns_after = {row[1]: row[2] for row in cursor.fetchall()}

        print("\n[*] Columnas finales en usuarios:")
        for col_name in sorted(columns_after.keys()):
            print(f"    - {col_name}")

        conn.close()
        return True

    except Exception as e:
        print(f"[ERROR] {type(e).__name__}: {e}")
        return False


if __name__ == "__main__":
    success = fix_database()
    exit(0 if success else 1)
