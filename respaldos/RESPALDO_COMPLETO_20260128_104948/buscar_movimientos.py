#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import sqlite3
import os

db_path = os.path.join("instance", "almacen_pinfra.db")
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

# Obtener ID de PROD-002
cursor.execute("SELECT id FROM productos WHERE sku = 'PROD-002'")
prod_id = cursor.fetchone()["id"]

print("=" * 80)
print("BÚSQUEDA COMPLETA DE TODAS LAS REQUISICIONES PARA PROD-002")
print("=" * 80)

# Buscar TODAS las requisiciones (sin filtro de estado)
cursor.execute(
    """
    SELECT 
        r.numero,
        r.estado,
        r.fecha_solicitud,
        rd.cantidad_solicitada,
        rd.cantidad_entregada,
        rd.id as detalle_id
    FROM requisiciones r
    JOIN requisiciones_detalle rd ON r.id = rd.requisicion_id
    WHERE rd.producto_id = ?
    ORDER BY r.numero
""",
    (prod_id,),
)

requisiciones = cursor.fetchall()

print(f"\nTotal de requisiciones: {len(requisiciones)}\n")

for req in requisiciones:
    estado_entrega = "✓ Entregada" if req["cantidad_entregada"] > 0 else "✗ Pendiente"
    print(
        f"{req['numero']:<15} | Solicitado: {req['cantidad_solicitada']:<5} | "
        f"Entregado: {req['cantidad_entregada']:<5} | Estado: {req['estado']:<15} | {estado_entrega}"
    )

# Ahora buscar si hay movimientos de inventario registrados
print("\n" + "=" * 80)
print("MOVIMIENTOS DE INVENTARIO REGISTRADOS")
print("=" * 80)

cursor.execute(
    """
    SELECT 
        mi.tipo_movimiento,
        mi.cantidad,
        mi.observaciones,
        mi.fecha
    FROM movimientos_inventario mi
    WHERE mi.producto_id = ?
    ORDER BY mi.fecha
""",
    (prod_id,),
)

movimientos = cursor.fetchall()

if movimientos:
    for mov in movimientos:
        print(
            f"Tipo: {mov['tipo_movimiento']:<15} | Cantidad: {mov['cantidad']:<5} | "
            f"Fecha: {mov['fecha'][:10]} | Obs: {mov['observaciones']}"
        )
else:
    print("❌ No hay movimientos registrados en movimientos_inventario")

# Otra tabla similar
print("\n" + "=" * 80)
print("TABLA: movimiento_inventario")
print("=" * 80)

cursor.execute(
    """
    SELECT 
        *
    FROM movimiento_inventario
    WHERE producto_id = ?
    ORDER BY fecha
""",
    (prod_id,),
)

movimientos2 = cursor.fetchall()

if movimientos2:
    cursor.execute("PRAGMA table_info(movimiento_inventario)")
    cols = [c[1] for c in cursor.fetchall()]
    for mov in movimientos2:
        print(f"Cantidad: {dict(mov)['cantidad']}")
else:
    print("No hay registros")

conn.close()
