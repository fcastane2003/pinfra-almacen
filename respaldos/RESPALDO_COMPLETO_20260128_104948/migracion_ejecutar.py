#!/usr/bin/env python
"""
Migración: Opción 2 - Trazabilidad Completa
"""
import sqlite3
import os

db_path = "instance/almacen_pinfra.db"

if not os.path.exists(db_path):
    print(f"❌ ERROR: Base de datos no encontrada")
    exit(1)

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("=" * 80)
print("EJECUTAR MIGRACIÓN: OPCIÓN 2 - TRAZABILIDAD COMPLETA")
print("=" * 80)
print()

# Verificar tabla existe
cursor.execute("PRAGMA table_info(movimientos_inventario)")
columns = {row[1] for row in cursor.fetchall()}

print("[*] Verificando estructura actual...")
existe_recepcion = "usuario_recepcion_id" in columns
existe_fecha = "fecha_recepcion" in columns
print(f'   - usuario_recepcion_id: {"EXISTE" if existe_recepcion else "NO EXISTE"}')
print(f'   - fecha_recepcion: {"EXISTE" if existe_fecha else "NO EXISTE"}')
print()

# Agregar columnas si no existen
print("[*] Agregando columnas de trazabilidad...")

if not existe_recepcion:
    cursor.execute(
        "ALTER TABLE movimientos_inventario ADD COLUMN usuario_recepcion_id INTEGER"
    )
    print("   + usuario_recepcion_id agregado")
else:
    print("   ℹ usuario_recepcion_id ya existe")

if not existe_fecha:
    cursor.execute(
        "ALTER TABLE movimientos_inventario ADD COLUMN fecha_recepcion DATETIME"
    )
    print("   + fecha_recepcion agregado")
else:
    print("   ℹ fecha_recepcion ya existe")

print()
print("[*] Actualizando estados de requisiciones...")

# Actualizar requisiciones: Completada -> Recibida
cursor.execute(
    'UPDATE requisiciones SET estado = "Recibida" WHERE estado = "Completada"'
)
requisiciones_updated = cursor.rowcount
print(f"   + Requisiciones actualizadas: {requisiciones_updated}")

# Actualizar requisiciones_estados (usa estado_nuevo, no estado)
cursor.execute(
    'UPDATE requisiciones_estados SET estado_nuevo = "Recibida" WHERE estado_nuevo = "Completada"'
)
estados_updated = cursor.rowcount
print(f"   + Registros de estado actualizados: {estados_updated}")

print()
print("[*] Creando índices de rendimiento...")

# Crear índices
try:
    cursor.execute(
        "CREATE INDEX IF NOT EXISTS idx_movimientos_usuario_recepcion ON movimientos_inventario(usuario_recepcion_id)"
    )
    print("   + Índice usuario_recepcion_id creado")
except Exception as e:
    print(f"   ℹ Índice usuario_recepcion_id: {str(e)[:30]}")

try:
    cursor.execute(
        "CREATE INDEX IF NOT EXISTS idx_movimientos_fecha_recepcion ON movimientos_inventario(fecha_recepcion)"
    )
    print("   + Índice fecha_recepcion creado")
except Exception as e:
    print(f"   ℹ Índice fecha_recepcion: {str(e)[:30]}")

conn.commit()

print()
print("✓ MIGRACIÓN COMPLETADA EXITOSAMENTE")
print()
print("[*] Métricas finales:")
cursor.execute("PRAGMA table_info(movimientos_inventario)")
final_columns = [row[1] for row in cursor.fetchall()]
print(f"   - Total de columnas: {len(final_columns)}")
print(f"   - Nueva arquitectura de trazabilidad: ACTIVA")
print()

conn.close()
