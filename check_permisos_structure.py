#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verificar estructura de roles_privilegios"""

import sqlite3

# Verificar estructura en el backup
print("=== ESTRUCTURA EN BACKUP ===\n")
conn = sqlite3.connect("backups/almacen_pinfra_COMPLETO_20260108_085029.db")
cursor = conn.cursor()

cursor.execute("PRAGMA table_info(roles_privilegios)")
for row in cursor.fetchall():
    print(f"  {row[1]}: {row[2]}")

# Ver ejemplo de permiso en backup
cursor.execute("SELECT COUNT(*) FROM roles_privilegios")
backup_count = cursor.fetchone()[0]
print(f"\nPermisos en backup: {backup_count}")

if backup_count > 0:
    cursor.execute("SELECT * FROM roles_privilegios LIMIT 1")
    col_names = [description[0] for description in cursor.description]
    row = cursor.fetchone()
    print("\nEjemplo:")
    for i, name in enumerate(col_names):
        print(f"  {name}: {row[i]}")

conn.close()

# Verificar estructura en BD corrupta (antes de restaurar)
print("\n\n=== ESTRUCTURA EN BD CORRUPTA (ACTUAL) ===\n")
conn2 = sqlite3.connect("instance/almacen_pinfra.db.corrupted_20260109_092338")
cursor2 = conn2.cursor()

cursor2.execute("PRAGMA table_info(roles_privilegios)")
for row in cursor2.fetchall():
    print(f"  {row[1]}: {row[2]}")

# Ver ejemplo de permiso en BD corrupta
cursor2.execute("SELECT COUNT(*) FROM roles_privilegios")
current_count = cursor2.fetchone()[0]
print(f"\nPermisos en BD corrupta: {current_count}")

if current_count > 0:
    cursor2.execute("SELECT * FROM roles_privilegios LIMIT 1")
    col_names = [description[0] for description in cursor2.description]
    row = cursor2.fetchone()
    print("\nEjemplo:")
    for i, name in enumerate(col_names):
        print(f"  {name}: {row[i]}")

conn2.close()
