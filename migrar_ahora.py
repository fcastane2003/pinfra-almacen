#!/usr/bin/env python
import sqlite3

db_path = "instance/almacen_pinfra.db"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Verificar si las columnas existen
cursor.execute("PRAGMA table_info(movimientos_inventario)")
columns = {row[1] for row in cursor.fetchall()}

print(f"Columnas actuales: {len(columns)}")
print(f'usuario_recepcion_id: {"SI" if "usuario_recepcion_id" in columns else "NO"}')
print(f'fecha_recepcion: {"SI" if "fecha_recepcion" in columns else "NO"}')

# Agregar si no existen
if "usuario_recepcion_id" not in columns:
    cursor.execute(
        "ALTER TABLE movimientos_inventario ADD COLUMN usuario_recepcion_id INTEGER"
    )
    print("✅ usuario_recepcion_id agregado")

if "fecha_recepcion" not in columns:
    cursor.execute(
        "ALTER TABLE movimientos_inventario ADD COLUMN fecha_recepcion DATETIME"
    )
    print("✅ fecha_recepcion agregado")

conn.commit()
conn.close()
print("✅ Migración completada")
