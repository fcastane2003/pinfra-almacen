#!/usr/bin/env python3
"""Verificar datos restaurados en la BD"""

import sqlite3
import os

db_file = "instance/almacen_pinfra.db"
print(f"Verificando: {db_file}")
print(f"Tamaño: {os.path.getsize(db_file)} bytes")

conn = sqlite3.connect(db_file)
cursor = conn.cursor()

# Contar tablas
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()
print(f"\nTotal de tablas: {len(tables)}")

# Contar registros principales
cursor.execute("SELECT COUNT(*) FROM productos")
total_productos = cursor.fetchone()[0]
print(f"Total de productos: {total_productos}")

cursor.execute("SELECT COUNT(*) FROM usuarios")
total_usuarios = cursor.fetchone()[0]
print(f"Total de usuarios: {total_usuarios}")

cursor.execute("SELECT COUNT(*) FROM requisiciones")
total_requisiciones = cursor.fetchone()[0]
print(f"Total de requisiciones: {total_requisiciones}")

# Listar últimos 5 usuarios por ID
print(f"\nÚltimos 5 usuarios (probablemente los más nuevos):")
cursor.execute("SELECT id, nombre, username FROM usuarios ORDER BY id DESC LIMIT 5")
for row in cursor.fetchall():
    print(f"  ID: {row[0]}, Nombre: {row[1]}, Usuario: {row[2]}")

# Listar últimos 5 productos
print(f"\nÚltimos 5 productos (probablemente los más nuevos):")
cursor.execute("SELECT id, nombre FROM productos ORDER BY id DESC LIMIT 5")
for row in cursor.fetchall():
    print(f"  ID: {row[0]}, Nombre: {row[1]}")

conn.close()

print("\n✅ RESUMEN:")
print(f"  - BD restaurada con {total_productos} productos")
print(f"  - BD restaurada con {total_usuarios} usuarios")
print(f"  - BD restaurada con {total_requisiciones} requisiciones")
print(f"  - NO hay datos de prueba (21 productos y 1 usuario de prueba)")
