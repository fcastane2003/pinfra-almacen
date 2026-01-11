#!/usr/bin/env python3
"""
Corrige el formato de las fechas en ordenes_compra directamente en SQL
"""
import sqlite3
from pathlib import Path

# Encontrar archivo instance/almacen_pinfra.db
db_paths = [
    Path("instance/almacen_pinfra.db"),
    Path("almacen_pinfra.db"),
]

db_file = None
for path in db_paths:
    if path.exists():
        db_file = path
        break

if not db_file:
    print("❌ No se encontró la base de datos")
    exit(1)

print(f"📁 Base de datos: {db_file}")
print("=" * 70)

conn = sqlite3.connect(str(db_file))
cursor = conn.cursor()

try:
    # Obtener los datos crudos
    cursor.execute(
        "SELECT id, numero, fecha_creacion, fecha_estimada_entrega, fecha_entrega_real, fecha_aprobacion FROM ordenes_compra"
    )
    ordenes = cursor.fetchall()

    print(f"\n📋 Total de órdenes: {len(ordenes)}\n")

    for orden_id, numero, fc, fe, fr, fa in ordenes:
        print(f"Orden {numero} (ID {orden_id}):")
        print(f"  fecha_creacion: {fc} ({type(fc).__name__})")
        print(f"  fecha_estimada_entrega: {fe} ({type(fe).__name__})")
        print(f"  fecha_entrega_real: {fr} ({type(fr).__name__})")
        print(f"  fecha_aprobacion: {fa} ({type(fa).__name__})")
        print()

except sqlite3.OperationalError as e:
    print(f"❌ Error: {e}")
finally:
    conn.close()
