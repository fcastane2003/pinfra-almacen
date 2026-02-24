#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para llenar usuario_recepcion_id en movimientos SALIDA de requisiciones Recibidas
"""

import sqlite3
from datetime import datetime

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("[*] Procesando requisiciones Recibidas...")

# Obtener todas las requisiciones con estado Recibida
cursor.execute(
    """
    SELECT id, solicitante_id, fecha_entrega
    FROM requisiciones
    WHERE estado = 'Recibida'
"""
)
requisiciones = cursor.fetchall()

print(f"[*] Encontradas {len(requisiciones)} requisiciones en estado Recibida")

actualizado = 0
for req_id, solicitante_id, fecha_entrega in requisiciones:
    # Para cada requisición, actualizar los movimientos SALIDA asociados
    cursor.execute(
        """
        SELECT id, fecha
        FROM movimientos_inventario
        WHERE referencia_tipo = 'requisicion'
        AND referencia_id = ?
        AND tipo = 'SALIDA'
        AND usuario_recepcion_id IS NULL
    """,
        (req_id,),
    )

    movimientos = cursor.fetchall()

    for mov_id, fecha_mov in movimientos:
        # Usar solicitante_id como usuario_recepcion
        # Y usar la fecha de entrega como fecha_recepcion (o la actual si no existe)
        fecha_rec = fecha_entrega if fecha_entrega else datetime.now()

        cursor.execute(
            """
            UPDATE movimientos_inventario
            SET usuario_recepcion_id = ?, fecha_recepcion = ?
            WHERE id = ?
        """,
            (solicitante_id, fecha_rec, mov_id),
        )

        actualizado += 1

conn.commit()

# Verificar resultado
cursor.execute(
    """
    SELECT COUNT(*) as con_recepcion
    FROM movimientos_inventario
    WHERE tipo = 'SALIDA' AND usuario_recepcion_id IS NOT NULL
"""
)
total_con_recepcion = cursor.fetchone()[0]

cursor.execute(
    """
    SELECT COUNT(*) as total
    FROM movimientos_inventario
    WHERE tipo = 'SALIDA'
"""
)
total_salida = cursor.fetchone()[0]

print(f"\n✓ ACTUALIZADO: {actualizado} movimientos")
print(f"✓ Total SALIDA con usuario_recepcion: {total_con_recepcion}/{total_salida}")

# Mostrar ejemplo
print("\n[*] Ejemplo del movimiento 725:")
cursor.execute(
    """
    SELECT id, referencia_id, usuario_id, usuario_recepcion_id, fecha_recepcion
    FROM movimientos_inventario
    WHERE id = 725
"""
)
resultado = cursor.fetchone()
if resultado:
    print(f"  ID: {resultado[0]}")
    print(f"  Requisición: {resultado[1]}")
    print(f"  Usuario Entrega (usuario_id): {resultado[2]}")
    print(f"  Usuario Recepción (usuario_recepcion_id): {resultado[3]}")
    print(f"  Fecha Recepción: {resultado[4]}")

conn.close()

print("\n✓ Proceso completado exitosamente")
