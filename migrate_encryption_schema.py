#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Migración para agregar campos de encriptación a Proveedores y Entregas
"""

from app import app, db
import sqlite3
from pathlib import Path


def migrate_database():
    """Agregar columnas de encriptación a la base de datos"""

    print("\n[*] Migrando base de datos para encriptación PII...")

    # Ruta de la base de datos
    db_path = Path("instance/almacen_pinfra.db")

    if not db_path.exists():
        print(f"[ERROR] Base de datos no encontrada: {db_path}")
        return False

    try:
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()

        # Tabla PROVEEDORES - Agregar columnas de encriptación
        print("\n[*] Migrando tabla 'proveedores'...")

        # Verificar si columnas ya existen
        cursor.execute("PRAGMA table_info(proveedores)")
        columns = {row[1] for row in cursor.fetchall()}

        if "_contacto_encrypted" not in columns:
            cursor.execute(
                "ALTER TABLE proveedores ADD COLUMN _contacto_encrypted VARCHAR(500)"
            )
            print("  [OK] Agregada columna _contacto_encrypted")
        else:
            print("  [*] Columna _contacto_encrypted ya existe")

        if "_email_encrypted" not in columns:
            cursor.execute(
                "ALTER TABLE proveedores ADD COLUMN _email_encrypted VARCHAR(500)"
            )
            print("  [OK] Agregada columna _email_encrypted")
        else:
            print("  [*] Columna _email_encrypted ya existe")

        if "_telefono_encrypted" not in columns:
            cursor.execute(
                "ALTER TABLE proveedores ADD COLUMN _telefono_encrypted VARCHAR(500)"
            )
            print("  [OK] Agregada columna _telefono_encrypted")
        else:
            print("  [*] Columna _telefono_encrypted ya existe")

        if "_encrypted" not in columns:
            cursor.execute(
                "ALTER TABLE proveedores ADD COLUMN _encrypted BOOLEAN DEFAULT 0"
            )
            print("  [OK] Agregada columna _encrypted")
        else:
            print("  [*] Columna _encrypted ya existe")

        # Tabla ENTREGAS - Agregar columnas de encriptación
        print("\n[*] Migrando tabla 'entregas'...")

        cursor.execute("PRAGMA table_info(entregas)")
        columns = {row[1] for row in cursor.fetchall()}

        if "_numero_recibido_por_encrypted" not in columns:
            cursor.execute(
                "ALTER TABLE entregas ADD COLUMN _numero_recibido_por_encrypted VARCHAR(500)"
            )
            print("  [OK] Agregada columna _numero_recibido_por_encrypted")
        else:
            print("  [*] Columna _numero_recibido_por_encrypted ya existe")

        if "_firma_digital_encrypted" not in columns:
            cursor.execute(
                "ALTER TABLE entregas ADD COLUMN _firma_digital_encrypted VARCHAR(1000)"
            )
            print("  [OK] Agregada columna _firma_digital_encrypted")
        else:
            print("  [*] Columna _firma_digital_encrypted ya existe")

        if "_encrypted" not in columns:
            cursor.execute(
                "ALTER TABLE entregas ADD COLUMN _encrypted BOOLEAN DEFAULT 0"
            )
            print("  [OK] Agregada columna _encrypted a entregas")
        else:
            print("  [*] Columna _encrypted ya existe en entregas")

        conn.commit()
        conn.close()

        print("\n[OK] Migración de base de datos completada exitosamente")
        return True

    except sqlite3.OperationalError as e:
        if "already exists" in str(e):
            print(f"[*] Las columnas ya existen: {e}")
            return True
        else:
            print(f"[ERROR] Error durante migración: {e}")
            return False
    except Exception as e:
        print(f"[ERROR] Error inesperado: {e}")
        return False


if __name__ == "__main__":
    with app.app_context():
        if migrate_database():
            print("\n[OK] Sistema listo para encriptación")
        else:
            print("\n[ERROR] Migración fallida")
