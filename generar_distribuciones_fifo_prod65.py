#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Auto-generar distribuciones FIFO para requisiciones entregadas del producto 65
"""
import sqlite3
from decimal import Decimal
from datetime import datetime

conn = sqlite3.connect(r"instance\almacen_pinfra.db")
cursor = conn.cursor()

PRODUCTO_ID = 65

print("=== GENERANDO DISTRIBUCIONES FIFO PARA PRODUCTO 65 ===\n")

# 1. Obtener lotes FIFO en orden (FIFO)
print("1. LOTES FIFO (en orden de entrada):")
cursor.execute(
    "SELECT id, numero_lote, cantidad_disponible FROM trazabilidad_lotes_fifo WHERE producto_id = ? ORDER BY fecha_entrada ASC",
    (PRODUCTO_ID,),
)
lotes = cursor.fetchall()
for lote in lotes:
    print(f"   - {lote[1]} (ID: {lote[0]}): {lote[2]} disponible")

# 2. Obtener requisiciones entregadas
print("\n2. REQUISICIONES ENTREGADAS:")
cursor.execute(
    """SELECT rd.id, r.numero, rd.cantidad_entregada, r.solicitante_id, r.fecha_entrega
       FROM requisiciones_detalle rd
       JOIN requisiciones r ON rd.requisicion_id = r.id
       WHERE rd.producto_id = ? AND rd.cantidad_entregada > 0
       ORDER BY r.fecha_entrega ASC""",
    (PRODUCTO_ID,),
)
requisiciones = cursor.fetchall()

for req in requisiciones:
    print(
        f"   - {req[1]} (RD-ID: {req[0]}): {req[2]} unidades, Usuario: {req[3]}, Fecha: {req[4]}"
    )

# 3. Crear distribuciones FIFO
print("\n3. CREANDO DISTRIBUCIONES...")

lote_index = 0
lote_actual = lotes[lote_index]
cantidad_disponible = lote_actual[2]
cantidad_asignada_en_lote = 0

for rd_id, req_numero, cantidad_entregada, usuario_id, fecha_entrega in requisiciones:
    cantidad_pendiente = cantidad_entregada

    print(f"\n   Procesando {req_numero} ({cantidad_entregada} unidades):")

    while cantidad_pendiente > 0:
        # Obtener lote actual
        if lote_index >= len(lotes):
            print(
                f"      ⚠️  ADVERTENCIA: Se acabaron los lotes, pero aún faltan {cantidad_pendiente} unidades"
            )
            break

        lote_actual = lotes[lote_index]
        lote_id = lote_actual[0]
        lote_numero = lote_actual[1]

        # Cantidad disponible en el lote
        cursor.execute(
            "SELECT cantidad_disponible FROM trazabilidad_lotes_fifo WHERE id = ?",
            (lote_id,),
        )
        cantidad_disponible = cursor.fetchone()[0]

        # Cantidad a asignar de este lote
        cantidad_a_asignar = min(cantidad_pendiente, cantidad_disponible)

        # Crear distribución
        ahora = datetime.utcnow()
        cursor.execute(
            """INSERT INTO distribucion_salidas_lote 
               (lote_id, requisicion_detalle_id, cantidad_asignada, fecha_asignacion, creado_en, actualizado_en)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (lote_id, rd_id, cantidad_a_asignar, fecha_entrega, ahora, ahora),
        )

        print(f"      → Lote {lote_numero}: {cantidad_a_asignar} unidades")

        # Actualizar lote
        nueva_disponible = cantidad_disponible - cantidad_a_asignar
        nueva_distribuida = (
            cursor.execute(
                "SELECT cantidad_distribuida FROM trazabilidad_lotes_fifo WHERE id = ?",
                (lote_id,),
            ).fetchone()[0]
            + cantidad_a_asignar
        )

        cursor.execute(
            """UPDATE trazabilidad_lotes_fifo 
               SET cantidad_disponible = ?, cantidad_distribuida = ?
               WHERE id = ?""",
            (nueva_disponible, nueva_distribuida, lote_id),
        )

        # Actualizar cantidad pendiente
        cantidad_pendiente -= cantidad_a_asignar

        # Si lote se acabó, pasar al siguiente
        if nueva_disponible == 0:
            lote_index += 1

# Guardar cambios
conn.commit()

# 4. Verificar resultado
print("\n4. VERIFICACIÓN DE DISTRIBUCIONES CREADAS:")
cursor.execute(
    """SELECT d.id, r.numero, l.numero_lote, d.cantidad_asignada, u.nombre, d.fecha_asignacion
       FROM distribucion_salidas_lote d
       JOIN trazabilidad_lotes_fifo l ON d.lote_id = l.id
       JOIN requisiciones_detalle rd ON d.requisicion_detalle_id = rd.id
       JOIN requisiciones r ON rd.requisicion_id = r.id
       JOIN usuarios u ON r.solicitante_id = u.id
       WHERE l.producto_id = ?
       ORDER BY d.fecha_asignacion ASC""",
    (PRODUCTO_ID,),
)

distribuciones = cursor.fetchall()
print(f"✓ Total distribuciones creadas: {len(distribuciones)}")
for dist in distribuciones:
    print(f"   - {dist[1]}: {dist[3]} unidades de lote {dist[2]} → {dist[4]}")

# 5. Verificar lotes actualizados
print("\n5. LOTES FIFO ACTUALIZADOS:")
cursor.execute(
    "SELECT numero_lote, cantidad_inicial, cantidad_disponible, cantidad_distribuida FROM trazabilidad_lotes_fifo WHERE producto_id = ? ORDER BY fecha_entrada ASC",
    (PRODUCTO_ID,),
)
lotes_actualizados = cursor.fetchall()
for lote in lotes_actualizados:
    print(
        f"   - {lote[0]}: Inicial={lote[1]}, Disponible={lote[2]}, Distribuida={lote[3]}"
    )

conn.close()
print("\n=== GENERACIÓN COMPLETADA ===")
