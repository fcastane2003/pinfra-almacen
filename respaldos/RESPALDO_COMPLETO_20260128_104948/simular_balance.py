#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script que simula exactamente el cálculo del módulo Balance Financiero
"""

import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("=" * 80)
print("SIMULACIÓN DEL CÁLCULO DEL BALANCE FINANCIERO")
print("=" * 80)

# 1. FACTURAS COMPLETADAS
print("\n1. FACTURAS COMPLETADAS (ENTRADAS)")
print("-" * 80)

cursor.execute(
    "SELECT SUM(CAST(total AS REAL)) FROM facturas WHERE estado = 'Completada'"
)
total_facturas = cursor.fetchone()[0] or 0

cursor.execute("SELECT COUNT(*) FROM facturas WHERE estado = 'Completada'")
cantidad_facturas = cursor.fetchone()[0]

print(f"  Cantidad: {cantidad_facturas}")
print(f"  Total: ${total_facturas:,.2f}")

# 2. REQUISICIONES CON ESTADO RECIBIDA/ENTREGADA/COMPLETADA
print("\n2. REQUISICIONES (SALIDAS)")
print("-" * 80)

# Obtener todas las requisiciones
cursor.execute(
    """
SELECT r.id, r.numero_requisicion, r.estado, COUNT(rd.id) as items
FROM requisiciones r
LEFT JOIN requisiciones_detalle rd ON r.id = rd.requisicion_id
WHERE r.estado IN ("Recibida", "recibida", "Entregada", "entregada", "Completada", "completada")
GROUP BY r.id
"""
)

requisiciones = cursor.fetchall()
total_requisiciones = 0
cantidad_requisiciones = len(requisiciones)

print(f"  Total requisiciones encontradas: {cantidad_requisiciones}")

# Calcular valor de cada requisición
for req_id, req_num, estado, items_count in requisiciones:
    req_total = 0

    # Obtener detalles de la requisición
    cursor.execute(
        """
    SELECT rd.producto_id, 
           CAST(COALESCE(rd.cantidad_entregada, rd.cantidad_solicitada, 0) AS REAL) as cantidad
    FROM requisiciones_detalle rd
    WHERE rd.requisicion_id = ?
    """,
        (req_id,),
    )

    detalles = cursor.fetchall()

    for producto_id, cantidad in detalles:
        # Obtener costo del producto
        cursor.execute(
            """
        SELECT CAST(COALESCE(costo_promedio, costo_unitario, 0) AS REAL) as costo
        FROM productos
        WHERE id = ?
        """,
            (producto_id,),
        )

        costo_row = cursor.fetchone()
        costo = costo_row[0] if costo_row else 0

        req_total += cantidad * costo

    total_requisiciones += req_total

print(f"  Total requisiciones: ${total_requisiciones:,.2f}")

# 3. BALANCE
print("\n3. BALANCE FINANCIERO")
print("-" * 80)

balance = total_facturas - total_requisiciones

print(f"  Entradas (Facturas):        ${total_facturas:,.2f}")
print(f"  Salidas (Requisiciones):    ${total_requisiciones:,.2f}")
print(f"  BALANCE:                    ${balance:,.2f}")

# 4. ANÁLISIS POR ESTADO DE REQUISICIONES
print("\n4. ANÁLISIS POR ESTADO")
print("-" * 80)

cursor.execute(
    """
SELECT r.estado, COUNT(DISTINCT r.id) as cantidad
FROM requisiciones r
WHERE r.estado IN ("Recibida", "recibida", "Entregada", "entregada", "Completada", "completada")
GROUP BY r.estado
"""
)

estados = cursor.fetchall()
for estado, cantidad in estados:
    print(f"  Estado '{estado}': {cantidad} requisiciones")

# 5. TOTAL SOLO REQUISICIONES 'RECIBIDA'
print("\n5. TOTAL SOLO REQUISICIONES CON ESTADO 'RECIBIDA'")
print("-" * 80)

cursor.execute(
    """
SELECT COUNT(DISTINCT r.id)
FROM requisiciones r
WHERE r.estado IN ("Recibida", "recibida")
"""
)

requisiciones_recibida = cursor.fetchone()[0]

total_recibida = 0
cursor.execute(
    """
SELECT r.id
FROM requisiciones r
WHERE r.estado IN ("Recibida", "recibida")
"""
)

requisiciones_recibida_ids = [row[0] for row in cursor.fetchall()]

for req_id in requisiciones_recibida_ids:
    cursor.execute(
        """
    SELECT rd.producto_id, 
           CAST(COALESCE(rd.cantidad_entregada, rd.cantidad_solicitada, 0) AS REAL) as cantidad
    FROM requisiciones_detalle rd
    WHERE rd.requisicion_id = ?
    """,
        (req_id,),
    )

    detalles = cursor.fetchall()

    for producto_id, cantidad in detalles:
        cursor.execute(
            """
        SELECT CAST(COALESCE(costo_promedio, costo_unitario, 0) AS REAL) as costo
        FROM productos
        WHERE id = ?
        """,
            (producto_id,),
        )

        costo_row = cursor.fetchone()
        costo = costo_row[0] if costo_row else 0

        total_recibida += cantidad * costo

print(f"  Requisiciones 'Recibida': {requisiciones_recibida}")
print(f"  Total: ${total_recibida:,.2f}")

# 6. BALANCE CON SOLO 'RECIBIDA'
print("\n6. BALANCE CON FILTRO SOLO 'RECIBIDA'")
print("-" * 80)

balance_recibida = total_facturas - total_recibida

print(f"  Entradas (Facturas):             ${total_facturas:,.2f}")
print(f"  Salidas (Requisiciones Recibida): ${total_recibida:,.2f}")
print(f"  BALANCE:                         ${balance_recibida:,.2f}")

conn.close()
print("\n" + "=" * 80)
print("ANÁLISIS COMPLETADO")
print("=" * 80)
