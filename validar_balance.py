#!/usr/bin/env python3
"""Validación exhaustiva de datos del Balance Financiero"""
import sqlite3
from decimal import Decimal

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("=" * 80)
print("VALIDACIÓN EXHAUSTIVA DE DATOS - BALANCE FINANCIERO")
print("=" * 80)

# ============================================================================
# 1. FACTURAS (ENTRADAS)
# ============================================================================
print("\n1. ANÁLISIS DE FACTURAS (ENTRADAS)")
print("-" * 80)

# Total facturas por estado
cursor.execute(
    """
    SELECT estado, COUNT(*) as cantidad, SUM(total) as total
    FROM facturas
    GROUP BY estado
    ORDER BY estado
"""
)
print("\nFacturas por estado:")
for estado, cant, total in cursor.fetchall():
    print(f"  {estado}: {cant} facturas, Total: ${total or 0:,.2f}")

# Solo facturas completadas
cursor.execute(
    """
    SELECT COUNT(*) as cantidad, SUM(total) as total
    FROM facturas
    WHERE estado = 'Completada'
"""
)
cant, total = cursor.fetchone()
print(f"\n✓ Facturas Completadas: {cant} unidades")
print(f"  Monto Total: ${total or 0:,.2f}")

# ============================================================================
# 2. REQUISICIONES (SALIDAS)
# ============================================================================
print("\n\n2. ANÁLISIS DE REQUISICIONES (SALIDAS)")
print("-" * 80)

# Total requisiciones por estado
cursor.execute(
    """
    SELECT estado, COUNT(*) as cantidad
    FROM requisiciones
    GROUP BY estado
    ORDER BY estado
"""
)
print("\nRequisiciones por estado:")
total_requisiciones = 0
for estado, cant in cursor.fetchall():
    print(f"  {estado}: {cant} requisiciones")
    total_requisiciones += cant
print(f"  TOTAL: {total_requisiciones} requisiciones")

# ============================================================================
# 3. CÁLCULO DE VALOR DE REQUISICIONES
# ============================================================================
print("\n\n3. CÁLCULO DE VALOR DE REQUISICIONES")
print("-" * 80)

# Método 1: Usando costo_promedio
cursor.execute(
    """
    SELECT SUM(rd.cantidad_entregada * p.costo_promedio) as total
    FROM requisiciones_detalle rd
    JOIN requisiciones r ON rd.requisicion_id = r.id
    JOIN productos p ON rd.producto_id = p.id
    WHERE r.estado IN ('Recibida', 'recibida', 'Entregada', 'entregada', 'Completada', 'completada')
    AND rd.cantidad_entregada IS NOT NULL
"""
)
total_costo_promedio = cursor.fetchone()[0] or 0
print(f"\nMétodo 1 - Usando costo_promedio:")
print(f"  Total: ${total_costo_promedio:,.2f}")

# Método 2: Usando costo_unitario si costo_promedio es nulo
cursor.execute(
    """
    SELECT SUM(
        CASE 
            WHEN rd.cantidad_entregada IS NOT NULL 
            THEN rd.cantidad_entregada * COALESCE(p.costo_promedio, p.costo_unitario, 0)
            ELSE 0
        END
    ) as total
    FROM requisiciones_detalle rd
    JOIN requisiciones r ON rd.requisicion_id = r.id
    JOIN productos p ON rd.producto_id = p.id
    WHERE r.estado IN ('Recibida', 'recibida', 'Entregada', 'entregada', 'Completada', 'completada')
"""
)
total_con_fallback = cursor.fetchone()[0] or 0
print(f"\nMétodo 2 - Usando costo_promedio CON fallback a costo_unitario:")
print(f"  Total: ${total_con_fallback:,.2f}")

# Método 3: Verificar items sin costo_promedio
cursor.execute(
    """
    SELECT COUNT(*) as sin_costo_promedio, SUM(rd.cantidad_entregada) as cantidad_total
    FROM requisiciones_detalle rd
    JOIN requisiciones r ON rd.requisicion_id = r.id
    JOIN productos p ON rd.producto_id = p.id
    WHERE r.estado IN ('Recibida', 'recibida', 'Entregada', 'entregada', 'Completada', 'completada')
    AND (p.costo_promedio IS NULL OR p.costo_promedio = 0)
    AND rd.cantidad_entregada IS NOT NULL
"""
)
sin_costo = cursor.fetchone()
print(f"\nMétodo 3 - Validación:")
print(f"  Items sin costo_promedio: {sin_costo[0]}")
print(f"  Cantidad total sin costo: {sin_costo[1] or 0}")

# Método 4: Desglose por estado individual
print(f"\nMétodo 4 - Desglose por estado:")
estados_buscar = ["Recibida", "Entregada", "Completada"]
for estado in estados_buscar:
    cursor.execute(
        f"""
        SELECT COUNT(DISTINCT r.id) as cant_req, 
               SUM(rd.cantidad_entregada * COALESCE(p.costo_promedio, p.costo_unitario, 0)) as total
        FROM requisiciones r
        JOIN requisiciones_detalle rd ON r.id = rd.requisicion_id
        JOIN productos p ON rd.producto_id = p.id
        WHERE r.estado = '{estado}'
        AND rd.cantidad_entregada IS NOT NULL
    """
    )
    cant_req, total = cursor.fetchone()
    print(f"  {estado}: {cant_req or 0} req, ${total or 0:,.2f}")

# ============================================================================
# 4. BALANCE
# ============================================================================
print("\n\n4. CÁLCULO DEL BALANCE")
print("-" * 80)

cursor.execute("SELECT SUM(total) FROM facturas WHERE estado = 'Completada'")
entradas = cursor.fetchone()[0] or 0

cursor.execute(
    """
    SELECT SUM(rd.cantidad_entregada * COALESCE(p.costo_promedio, p.costo_unitario, 0))
    FROM requisiciones_detalle rd
    JOIN requisiciones r ON rd.requisicion_id = r.id
    JOIN productos p ON rd.producto_id = p.id
    WHERE r.estado IN ('Recibida', 'recibida', 'Entregada', 'entregada', 'Completada', 'completada')
    AND rd.cantidad_entregada IS NOT NULL
"""
)
salidas = cursor.fetchone()[0] or 0

balance = entradas - salidas

print(f"\nEntradas (Facturas Completadas): ${entradas:,.2f}")
print(f"Salidas (Requisiciones):         ${salidas:,.2f}")
print(f"{'─' * 50}")
print(f"BALANCE:                         ${balance:,.2f}")
if balance >= 0:
    print(f"Estado: POSITIVO (Entradas > Salidas)")
else:
    print(f"Estado: NEGATIVO (Salidas > Entradas)")

# ============================================================================
# 5. VERIFICACIÓN DE DATOS POR REQUISICIÓN
# ============================================================================
print("\n\n5. VERIFICACIÓN DETALLADA (primeras 5 requisiciones)")
print("-" * 80)

cursor.execute(
    """
    SELECT r.id, r.numero, r.estado, COUNT(rd.id) as items,
           SUM(COALESCE(rd.cantidad_entregada, 0)) as cantidad_total
    FROM requisiciones r
    LEFT JOIN requisiciones_detalle rd ON r.id = rd.requisicion_id
    WHERE r.estado IN ('Recibida', 'recibida', 'Entregada', 'entregada', 'Completada', 'completada')
    GROUP BY r.id
    LIMIT 5
"""
)

requisiciones = cursor.fetchall()
for req_id, numero, estado, items, cantidad in requisiciones:
    cursor.execute(
        """
        SELECT SUM(rd.cantidad_entregada * COALESCE(p.costo_promedio, p.costo_unitario, 0))
        FROM requisiciones_detalle rd
        JOIN productos p ON rd.producto_id = p.id
        WHERE rd.requisicion_id = ?
    """,
        (req_id,),
    )
    total_req = cursor.fetchone()[0] or 0
    print(f"\n  Req #{numero} ({estado})")
    print(f"    Items: {items}, Cantidad: {cantidad}, Valor: ${total_req:,.2f}")

# ============================================================================
# 6. VALIDACIÓN CROSS-CHECK
# ============================================================================
print("\n\n6. VALIDACIÓN CROSS-CHECK")
print("-" * 80)

# Total de líneas
cursor.execute("SELECT COUNT(*) FROM requisiciones_detalle")
total_lineas = cursor.fetchone()[0]
print(f"\nTotal líneas en requisiciones_detalle: {total_lineas}")

# Líneas con cantidad_entregada
cursor.execute(
    "SELECT COUNT(*) FROM requisiciones_detalle WHERE cantidad_entregada IS NOT NULL"
)
lineas_con_cantidad = cursor.fetchone()[0]
print(f"Líneas con cantidad_entregada: {lineas_con_cantidad}")

# Líneas sin cantidad_entregada
cursor.execute(
    "SELECT COUNT(*) FROM requisiciones_detalle WHERE cantidad_entregada IS NULL"
)
lineas_sin_cantidad = cursor.fetchone()[0]
print(f"Líneas sin cantidad_entregada (nulas): {lineas_sin_cantidad}")

conn.close()
print("\n" + "=" * 80)
print("VALIDACIÓN COMPLETADA")
print("=" * 80)
