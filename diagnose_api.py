#!/usr/bin/env python3
"""Script para diagnosticar errores en los endpoints de API"""

import sqlite3
import json

db_file = "instance/almacen_pinfra.db"
conn = sqlite3.connect(db_file)
cursor = conn.cursor()

print("[*] DIAGNÓSTICO DE ENDPOINTS DE API")
print("=" * 60)

# 1. Verificar tabla proveedores
print("\n[1] TABLA: proveedores")
cursor.execute("PRAGMA table_info(proveedores)")
columns = [col[1] for col in cursor.fetchall()]
print(f"    Columnas: {columns}")

cursor.execute("SELECT COUNT(*) FROM proveedores")
count = cursor.fetchone()[0]
print(f"    Total de registros: {count}")

if count > 0:
    cursor.execute("SELECT * FROM proveedores LIMIT 1")
    row = cursor.fetchone()
    print(f"    Primer registro: {row}")

# 2. Verificar tabla ordenes_compra
print("\n[2] TABLA: ordenes_compra")
cursor.execute("PRAGMA table_info(ordenes_compra)")
columns = [col[1] for col in cursor.fetchall()]
print(f"    Columnas: {columns}")

cursor.execute("SELECT COUNT(*) FROM ordenes_compra")
count = cursor.fetchone()[0]
print(f"    Total de registros: {count}")

if count > 0:
    cursor.execute("SELECT * FROM ordenes_compra LIMIT 1")
    row = cursor.fetchone()
    print(f"    Primer registro: {row}")

# 3. Verificar tabla requisiciones
print("\n[3] TABLA: requisiciones")
cursor.execute("PRAGMA table_info(requisiciones)")
columns = [col[1] for col in cursor.fetchall()]
print(f"    Columnas: {columns}")

cursor.execute("SELECT COUNT(*) FROM requisiciones")
count = cursor.fetchone()[0]
print(f"    Total de registros: {count}")

# 4. Verificar tabla usuarios
print("\n[4] TABLA: usuarios (para relación con requisiciones)")
cursor.execute("PRAGMA table_info(usuarios)")
columns = [col[1] for col in cursor.fetchall()]
print(f"    Columnas: {columns}")

conn.close()

print("\n" + "=" * 60)
print("[*] Para obtener más información, revisar logs del servidor Flask")
