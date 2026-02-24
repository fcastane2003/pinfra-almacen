import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("=" * 90)
print("ANÁLISIS COMPARATIVO: DATOS DEL USUARIO vs DATOS EN BD")
print("=" * 90)

# 1. ANÁLISIS DE FACTURAS
print("\n1. FACTURAS - ANÁLISIS POR ESTADO")
print("-" * 90)

cursor.execute(
    """
SELECT estado, COUNT(*) as cantidad, SUM(CAST(total AS REAL)) as total
FROM facturas
GROUP BY estado
ORDER BY estado
"""
)

facturas_por_estado = cursor.fetchall()
total_todas_facturas = 0

print(f"  Estado          | Cantidad | Total")
print(f"  " + "-" * 50)
for estado, cant, total in facturas_por_estado:
    total = total or 0
    total_todas_facturas += total
    print(f"  {estado:15} | {cant:8} | ${total:,.2f}")

print(f"  " + "-" * 50)
print(f"  TOTAL TODAS      |          | ${total_todas_facturas:,.2f}")

# 2. COMPARACIÓN
print("\n2. COMPARACIÓN: USUARIO vs BD")
print("-" * 90)

usuario_facturas = 171686.65
nuestro_calculo = 148005.73
diferencia = usuario_facturas - nuestro_calculo

print(f"  Usuario reporta (Facturas Registradas):  ${usuario_facturas:,.2f}")
print(f"  Nuestro cálculo (Completada):            ${nuestro_calculo:,.2f}")
print(f"  Total en BD (todas):                     ${total_todas_facturas:,.2f}")
print(f"  Diferencia Usuario - Completada:        ${diferencia:,.2f}")

# 3. VERIFICAR FACTURAS_DETALLE
print("\n3. ANÁLISIS DE FACTURAS_DETALLE")
print("-" * 90)

cursor.execute(
    """
SELECT SUM(CAST(monto AS REAL)) as total_monto,
       SUM(CAST(cantidad * precio_unitario AS REAL)) as total_calculado
FROM facturas_detalle
"""
)

total_monto, total_calc = cursor.fetchone()
print(f"  Total por campo 'monto':        ${total_monto or 0:,.2f}")
print(f"  Total por cálculo (qty x precio): ${total_calc or 0:,.2f}")

# 4. ÓRDENES DE COMPRA
print("\n4. ÓRDENES DE COMPRA")
print("-" * 90)

cursor.execute(
    """
SELECT estado, COUNT(*) as cantidad, SUM(CAST(total AS REAL)) as total
FROM ordenes_compra
GROUP BY estado
ORDER BY estado
"""
)

ordenes = cursor.fetchall()
total_ordenes = 0

print(f"  Estado          | Cantidad | Total")
print(f"  " + "-" * 50)
for estado, cant, total in ordenes:
    total = total or 0
    total_ordenes += total
    print(f"  {estado:15} | {cant:8} | ${total:,.2f}")

print(f"  " + "-" * 50)
print(f"  TOTAL ÓRDENES    |          | ${total_ordenes:,.2f}")

# 5. REQUISICIONES
print("\n5. REQUISICIONES")
print("-" * 90)

cursor.execute(
    """
SELECT r.estado, COUNT(DISTINCT r.id) as cantidad,
       SUM(CAST(COALESCE(rd.cantidad_entregada, rd.cantidad_solicitada, 0) * 
                COALESCE(p.costo_promedio, p.costo_unitario, 0) AS REAL)) as total
FROM requisiciones r
LEFT JOIN requisiciones_detalle rd ON r.id = rd.requisicion_id
LEFT JOIN productos p ON rd.producto_id = p.id
GROUP BY r.estado
ORDER BY r.estado
"""
)

requisiciones = cursor.fetchall()
total_reqs = 0

print(f"  Estado          | Cantidad | Total")
print(f"  " + "-" * 50)
for estado, cant, total in requisiciones:
    total = total or 0
    total_reqs += total
    print(f"  {estado:15} | {cant:8} | ${total:,.2f}")

print(f"  " + "-" * 50)
print(f"  TOTAL REQS       |          | ${total_reqs:,.2f}")

# 6. BALANCE FINANCIERO SEGÚN DIFERENTES CÁLCULOS
print("\n6. BALANCE FINANCIERO - DIFERENTES ESCENARIOS")
print("-" * 90)

print(f"\n  Escenario A (Facturas Completada vs Requisiciones Recibida):")
print(f"    Entradas:  ${nuestro_calculo:,.2f}")
print(f"    Salidas:   $34,116.54")
print(f"    BALANCE:   ${nuestro_calculo - 34116.54:,.2f}")

print(f"\n  Escenario B (Todas las Facturas vs Requisiciones Recibida):")
print(f"    Entradas:  ${total_todas_facturas:,.2f}")
print(f"    Salidas:   $34,116.54")
print(f"    BALANCE:   ${total_todas_facturas - 34116.54:,.2f}")

print(f"\n  Escenario C (Lo que el usuario reporta):")
print(f"    Entradas:  $171,686.65 (Facturas Registradas)")
print(f"    Salidas:   $34,118.46 (Requisiciones Entregadas)")
print(f"    BALANCE:   ${171686.65 - 34118.46:,.2f}")

# 7. DISCREPANCIA EN FACTURAS
print("\n7. INVESTIGACIÓN DE DISCREPANCIA EN FACTURAS")
print("-" * 90)

cursor.execute(
    """
SELECT COUNT(*) as total_facturas_registros
FROM facturas
"""
)

total_facturas_registros = cursor.fetchone()[0]
print(f"  Total de registros en tabla facturas: {total_facturas_registros}")

cursor.execute(
    """
SELECT f.estado, COUNT(f.id) as cantidad, SUM(CAST(f.total AS REAL)) as total_campo,
       SUM(CAST(fd.cantidad * fd.precio_unitario AS REAL)) as total_detalles
FROM facturas f
LEFT JOIN facturas_detalle fd ON f.id = fd.factura_id
GROUP BY f.estado
"""
)

facturas_detalles = cursor.fetchall()
print(f"\n  Estado          | Cantidad | Por campo total | Por detalles")
print(f"  " + "-" * 70)
for estado, cant, total_campo, total_detalles in facturas_detalles:
    total_campo = total_campo or 0
    total_detalles = total_detalles or 0
    diferencia_local = abs(total_campo - total_detalles)
    print(f"  {estado:15} | {cant:8} | ${total_campo:>14,.2f} | ${total_detalles:,.2f}")
    if diferencia_local > 0.01:
        print(f"  {'':15} | {'':8} | Diferencia: ${diferencia_local:,.2f}")

conn.close()
print("\n" + "=" * 90)
