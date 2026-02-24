"""
Script para actualizar la estructura de la tabla lotes - Agregar campos faltantes
"""

import sqlite3
import os

# Ruta a la base de datos
DB_PATH = os.path.join(os.path.dirname(__file__), "instance", "almacen_pinfra.db")

if not os.path.exists(DB_PATH):
    print(f"❌ Base de datos no encontrada: {DB_PATH}")
    exit(1)

print(f"📊 Conectando a: {DB_PATH}")
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Primero, revisar la estructura actual
print("\n📋 Estructura actual de la tabla 'lotes':")
cursor.execute("PRAGMA table_info(lotes)")
columns = cursor.fetchall()
existing_columns = {col[1] for col in columns}
print(f"Columnas actuales: {existing_columns}")

# Agregar columnas faltantes si no existen
columns_to_add = [("fecha_salida", "DATETIME"), ("ubicacion_salida", "VARCHAR(255)")]

for col_name, col_type in columns_to_add:
    if col_name not in existing_columns:
        print(f"\n➕ Agregando columna '{col_name}' de tipo '{col_type}'...")
        try:
            cursor.execute(f"ALTER TABLE lotes ADD COLUMN {col_name} {col_type}")
            print(f"✅ Columna '{col_name}' agregada exitosamente")
        except sqlite3.OperationalError as e:
            print(f"⚠️  Error al agregar '{col_name}': {e}")
    else:
        print(f"✓ La columna '{col_name}' ya existe")

conn.commit()

# Verificar cambios
print("\n📋 Estructura final de la tabla 'lotes':")
cursor.execute("PRAGMA table_info(lotes)")
columns = cursor.fetchall()
for col in columns:
    print(f"  - {col[1]} ({col[2]})")

# Estadísticas
cursor.execute("SELECT COUNT(*) FROM lotes")
count = cursor.fetchone()[0]
print(f"\n📦 Total de lotes en BD: {count}")

cursor.execute("SELECT COUNT(*) FROM lotes WHERE cantidad_disponible > 0")
count_activos = cursor.fetchone()[0]
print(f"📦 Lotes con stock disponible: {count_activos}")

# Revisar nulos en costo_unitario
cursor.execute("SELECT COUNT(*) FROM lotes WHERE costo_unitario IS NULL")
count_sin_costo = cursor.fetchone()[0]
print(f"⚠️  Lotes sin costo_unitario: {count_sin_costo}")

conn.close()
print("\n✅ Base de datos actualizada correctamente")
