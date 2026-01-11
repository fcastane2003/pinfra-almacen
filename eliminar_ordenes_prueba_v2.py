#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Eliminar órdenes de compra de prueba del sistema
Órdenes: OC-1-1, OC-2-1, OC-3-1, OC-1-2, OC-2-2, OC-3-2, OC-1-3, OC-2-3, OC-3-3
"""
import sqlite3

conn = sqlite3.connect(r"instance\almacen_pinfra.db")
cursor = conn.cursor()

# Órdenes a eliminar
ordenes_a_eliminar = [
    "OC-1-3",
    "OC-2-3",
    "OC-3-3",
    "OC-1-2",
    "OC-2-2",
    "OC-3-2",
    "OC-1-1",
    "OC-2-1",
    "OC-3-1",
]

print("=== ELIMINANDO ÓRDENES DE COMPRA DE PRUEBA ===\n")

# 1. Encontrar IDs de las órdenes
print("1. Buscando órdenes a eliminar...")
orden_ids = []
for orden_numero in ordenes_a_eliminar:
    cursor.execute("SELECT id FROM ordenes_compra WHERE numero = ?", (orden_numero,))
    result = cursor.fetchone()
    if result:
        orden_ids.append((orden_numero, result[0]))
        print(f"   ✓ {orden_numero} (ID: {result[0]})")
    else:
        print(f"   ✗ {orden_numero} no encontrada")

if not orden_ids:
    print("\n❌ No se encontraron órdenes a eliminar")
    conn.close()
    exit(1)

print(f"\n✓ Total órdenes encontradas: {len(orden_ids)}\n")

# 2. Eliminar en orden correcto (respetando foreign keys)
print("2. Eliminando registros relacionados...\n")

total_eliminados = 0

for orden_numero, orden_id in orden_ids:
    print(f"   Procesando {orden_numero} (ID: {orden_id}):")

    # a) Encontrar lotes FIFO de esta orden
    cursor.execute(
        "SELECT id FROM trazabilidad_lotes_fifo WHERE orden_compra_id = ?", (orden_id,)
    )
    lotes = cursor.fetchall()

    if lotes:
        lote_ids = [l[0] for l in lotes]
        print(f"      - Encontrados {len(lotes)} lotes FIFO")

        # Eliminar distribuciones de salida para estos lotes
        for lote_id in lote_ids:
            cursor.execute(
                "DELETE FROM distribucion_salidas_lote WHERE lote_id = ?", (lote_id,)
            )
            deleted = cursor.rowcount
            if deleted > 0:
                print(f"        • Eliminadas {deleted} distribuciones del lote")

        # Eliminar los lotes FIFO
        cursor.execute(
            "DELETE FROM trazabilidad_lotes_fifo WHERE orden_compra_id = ?", (orden_id,)
        )
        deleted = cursor.rowcount
        print(f"      - Eliminados {deleted} lotes FIFO")
        total_eliminados += deleted

    # b) Eliminar detalles de orden de compra (tabla correcta)
    cursor.execute(
        "DELETE FROM ordenes_compra_detalle WHERE orden_compra_id = ?", (orden_id,)
    )
    deleted = cursor.rowcount
    if deleted > 0:
        print(f"      - Eliminados {deleted} detalles de orden")
        total_eliminados += deleted

    # c) Eliminar la orden de compra
    cursor.execute("DELETE FROM ordenes_compra WHERE id = ?", (orden_id,))
    deleted = cursor.rowcount
    if deleted > 0:
        print(f"      - Eliminada orden de compra")
        total_eliminados += deleted

    print()

# 3. Confirmar cambios
conn.commit()

print(f"✅ ELIMINACIÓN COMPLETADA")
print(f"   Total registros eliminados: {total_eliminados}")
print(f"\n   Las siguientes órdenes han sido removidas del sistema:")
for orden_numero, _ in orden_ids:
    print(f"   - {orden_numero}")

# 4. Verificar que se eliminaron
print("\n3. Verificando eliminación...\n")
cursor.execute(
    "SELECT COUNT(*) FROM ordenes_compra WHERE numero IN ({})".format(
        ",".join("?" * len(ordenes_a_eliminar))
    ),
    ordenes_a_eliminar,
)

count = cursor.fetchone()[0]
if count == 0:
    print("   ✅ Todas las órdenes fueron eliminadas exitosamente")
else:
    print(f"   ⚠️  Aún quedan {count} órdenes en el sistema")

conn.close()
print("\n=== PROCESO COMPLETADO ===")
