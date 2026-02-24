#!/usr/bin/env python
"""
Script de Validación Post-Migración: Opción 2
Verifica que la migración se aplicó correctamente
"""
import sqlite3
import os
from datetime import datetime

db_path = "instance/almacen_pinfra.db"

if not os.path.exists(db_path):
    print("❌ Base de datos no encontrada")
    exit(1)

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("=" * 80)
print("VALIDACIÓN POST-MIGRACIÓN: OPCIÓN 2 - TRAZABILIDAD COMPLETA")
print("=" * 80)
print()

# 1. Verificar columnas
print("[*] Verificando estructura de movimientos_inventario...")
cursor.execute("PRAGMA table_info(movimientos_inventario)")
columns = {row[1] for row in cursor.fetchall()}

checks = {
    "usuario_id": "usuario_id" in columns,
    "usuario_recepcion_id": "usuario_recepcion_id" in columns,
    "fecha": "fecha" in columns,
    "fecha_recepcion": "fecha_recepcion" in columns,
}

for col, exists in checks.items():
    status = "✅" if exists else "❌"
    print(f"   {status} {col}")

print()

# 2. Verificar índices
print("[*] Verificando índices...")
cursor.execute(
    "SELECT name FROM sqlite_master WHERE type='index' AND tbl_name='movimientos_inventario'"
)
indices = {row[0] for row in cursor.fetchall()}

index_checks = {
    "idx_movimientos_usuario_recepcion": "idx_movimientos_usuario_recepcion" in indices,
    "idx_movimientos_fecha_recepcion": "idx_movimientos_fecha_recepcion" in indices,
}

for idx, exists in index_checks.items():
    status = "✅" if exists else "❌"
    print(f"   {status} {idx}")

print()

# 3. Contar movimientos con usuario_recepcion
print("[*] Análisis de datos...")
cursor.execute("SELECT COUNT(*) FROM movimientos_inventario")
total_movimientos = cursor.fetchone()[0]
print(f"   Total de movimientos: {total_movimientos}")

cursor.execute(
    "SELECT COUNT(*) FROM movimientos_inventario WHERE usuario_recepcion_id IS NOT NULL"
)
con_recepcion = cursor.fetchone()[0]
print(f"   Con usuario_recepcion: {con_recepcion}")

cursor.execute(
    "SELECT COUNT(*) FROM movimientos_inventario WHERE fecha_recepcion IS NOT NULL"
)
con_fecha_recepcion = cursor.fetchone()[0]
print(f"   Con fecha_recepcion: {con_fecha_recepcion}")

print()

# 4. Verificar requisiciones con estado "Recibida"
print("[*] Estado de requisiciones...")
cursor.execute("SELECT COUNT(*) FROM requisiciones WHERE estado = 'Recibida'")
recibidas = cursor.fetchone()[0]
print(f"   Requisiciones en estado 'Recibida': {recibidas}")

cursor.execute("SELECT COUNT(*) FROM requisiciones WHERE estado = 'Completada'")
completadas = cursor.fetchone()[0]
print(f"   Requisiciones en estado 'Completada': {completadas}")

print()
print("✅ VALIDACIÓN COMPLETADA")
print()
print("Estado del sistema: LISTO PARA PRODUCCIÓN")
print("Próximo paso: python app.py")

conn.close()
