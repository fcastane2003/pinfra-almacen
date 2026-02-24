#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para cambiar TODAS las observaciones a "Salida por Requisición"
- De: "Entrega por Requisición REQ-XXXXXX"
- De: "Correccion automatica - Req REQ-XXXXXX"
- A: "Salida por Requisición REQ-XXXXXX"
"""

import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("[*] Corrigiendo TODAS las observaciones...")

# Cambio 1: "Entrega por Requisición" -> "Salida por Requisición"
cursor.execute(
    """
    UPDATE movimientos_inventario
    SET observaciones = REPLACE(observaciones, 'Entrega por Requisición', 'Salida por Requisición')
    WHERE observaciones LIKE 'Entrega por Requisición%'
"""
)
cambios_1 = cursor.rowcount

# Cambio 2: "Correccion automatica - Req REQ-" -> "Salida por Requisición REQ-"
cursor.execute(
    """
    UPDATE movimientos_inventario
    SET observaciones = REPLACE(observaciones, 'Correccion automatica - Req REQ-', 'Salida por Requisición REQ-')
    WHERE observaciones LIKE 'Correccion automatica - Req REQ-%'
"""
)
cambios_2 = cursor.rowcount

conn.commit()

print(f"✓ Cambios 'Entrega' -> 'Salida': {cambios_1}")
print(f"✓ Cambios 'Correccion automatica' -> 'Salida': {cambios_2}")
print(f"✓ TOTAL ACTUALIZADO: {cambios_1 + cambios_2} movimientos")

# Verificar resultado
cursor.execute(
    """
    SELECT COUNT(*) as total
    FROM movimientos_inventario
    WHERE observaciones LIKE 'Salida por Requisición%'
"""
)
con_salida = cursor.fetchone()[0]

print(f"\n✓ Total con 'Salida por Requisición': {con_salida}")

# Mostrar ejemplos
print("\n[*] Ejemplos de observaciones corregidas:")
cursor.execute(
    """
    SELECT id, observaciones
    FROM movimientos_inventario
    WHERE observaciones LIKE 'Salida por Requisición%'
    LIMIT 10
"""
)
for row in cursor.fetchall():
    print(f"  ID {row[0]}: {row[1]}")

# Verificar que NO quedan "Entrega" ni "Correccion"
cursor.execute(
    """
    SELECT COUNT(*) as total
    FROM movimientos_inventario
    WHERE observaciones LIKE 'Entrega%' OR observaciones LIKE 'Correccion%'
"""
)
pendientes = cursor.fetchone()[0]

if pendientes == 0:
    print(f"\n✓✓✓ PERFECTO: No quedan observaciones sin corregir")
else:
    print(f"\n⚠ Pendientes: {pendientes} observaciones sin corregir")

conn.close()

print("\n✓ Proceso completado exitosamente")
