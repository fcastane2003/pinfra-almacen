#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para cambiar observaciones de "Entrega por Requisición" a "Salida por Requisición"
"""

import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("[*] Cambiando observaciones...")

# Buscar y reemplazar
cursor.execute(
    """
    SELECT COUNT(*) as total
    FROM movimientos_inventario
    WHERE observaciones LIKE 'Entrega por Requisición%'
"""
)
total = cursor.fetchone()[0]

print(f"[*] Encontrados {total} movimientos para actualizar")

# Realizar el cambio
cursor.execute(
    """
    UPDATE movimientos_inventario
    SET observaciones = REPLACE(observaciones, 'Entrega por Requisición', 'Salida por Requisición')
    WHERE observaciones LIKE 'Entrega por Requisición%'
"""
)

actualizado = cursor.rowcount
conn.commit()

print(f"✓ ACTUALIZADO: {actualizado} movimientos")

# Verificar resultado
cursor.execute(
    """
    SELECT COUNT(*) as total
    FROM movimientos_inventario
    WHERE observaciones LIKE 'Salida por Requisición%'
"""
)
con_salida = cursor.fetchone()[0]

print(f"✓ Total con 'Salida por Requisición': {con_salida}")

# Mostrar ejemplos
print("\n[*] Ejemplos de observaciones actualizadas:")
cursor.execute(
    """
    SELECT id, observaciones
    FROM movimientos_inventario
    WHERE observaciones LIKE 'Salida por Requisición%'
    LIMIT 5
"""
)
for row in cursor.fetchall():
    print(f"  ID {row[0]}: {row[1]}")

conn.close()

print("\n✓ Proceso completado exitosamente")
