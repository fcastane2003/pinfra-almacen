"""
Script para recrear la tabla 'lotes' con las nuevas columnas de trazabilidad
"""

import sqlite3
import os
from pathlib import Path

db_path = r"c:\Users\francisco.castaneda\almacen-pinfra\instance\almacen_pinfra.db"

print("=" * 70)
print("Reconstrir tabla 'lotes' con nuevas columnas de trazabilidad")
print("=" * 70)

if not os.path.exists(db_path):
    print(f"\n❌ Base de datos no encontrada: {db_path}")
    exit(1)

# Conectar a la base de datos
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Verificar si la tabla existe
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='lotes'")
table_exists = cursor.fetchone()

if not table_exists:
    print("\n❌ La tabla 'lotes' no existe. Abortando.")
    conn.close()
    exit(1)

print("\n1. Verificando estructura actual de la tabla 'lotes'...")
cursor.execute("PRAGMA table_info(lotes)")
columns = cursor.fetchall()
column_names = [col[1] for col in columns]

print(f"   Columnas encontradas: {len(columns)}")
for col in columns:
    print(f"     - {col[1]} ({col[2]})")

# Verificar si ya tiene las columnas nuevas
has_fecha_salida = "fecha_salida" in column_names
has_ubicacion_salida = "ubicacion_salida" in column_names

if has_fecha_salida and has_ubicacion_salida:
    print("\n✓ La tabla YA contiene las columnas de trazabilidad.")
    conn.close()
    exit(0)

print(
    f"\n2. Faltante: fecha_salida={not has_fecha_salida}, ubicacion_salida={not has_ubicacion_salida}"
)

# Si la tabla no tiene las columnas, necesitamos reconstruirla
print("\n3. Intentando agregar columnas faltantes...")

if not has_fecha_salida:
    try:
        cursor.execute("ALTER TABLE lotes ADD COLUMN fecha_salida DATETIME")
        print("   ✓ Columna 'fecha_salida' agregada")
    except sqlite3.OperationalError as e:
        print(f"   ⚠ No se pudo agregar 'fecha_salida': {e}")

if not has_ubicacion_salida:
    try:
        cursor.execute("ALTER TABLE lotes ADD COLUMN ubicacion_salida VARCHAR(255)")
        print("   ✓ Columna 'ubicacion_salida' agregada")
    except sqlite3.OperationalError as e:
        print(f"   ⚠ No se pudo agregar 'ubicacion_salida': {e}")

conn.commit()

# Verificar resultado final
print("\n4. Estructura final de la tabla 'lotes':")
cursor.execute("PRAGMA table_info(lotes)")
columns = cursor.fetchall()

for col in columns:
    print(f"   - {col[1]} ({col[2]})")

conn.close()

print("\n" + "=" * 70)
print("✓ Proceso completado")
print("=" * 70)
