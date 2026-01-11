#!/usr/bin/env python3
"""
Corrige la fecha de OC-INICIAL
"""
import sqlite3
from pathlib import Path

db_file = Path("instance/almacen_pinfra.db")

if not db_file.exists():
    print("❌ No se encontró la base de datos")
    exit(1)

print(f"📁 Corrigiendo base de datos: {db_file}")
print("=" * 70)

conn = sqlite3.connect(str(db_file))
cursor = conn.cursor()

try:
    # Actualizar la fecha mal formateada de OC-INICIAL
    cursor.execute(
        "UPDATE ordenes_compra SET fecha_creacion = '2025-01-01' WHERE numero = 'OC-INICIAL'"
    )

    print(f"\n✅ Actualizado: {cursor.rowcount} filas actualizadas")

    # Verificar
    cursor.execute(
        "SELECT numero, fecha_creacion FROM ordenes_compra WHERE numero = ?",
        ("OC-INICIAL",),
    )
    result = cursor.fetchone()
    if result:
        print(f"\n✓ Verificación:")
        print(f"  Número: {result[0]}")
        print(f"  Fecha: {result[1]}")

    conn.commit()
    print(f"\n✅ Base de datos actualizada correctamente")

except Exception as e:
    print(f"❌ Error: {e}")
    conn.rollback()
finally:
    conn.close()
