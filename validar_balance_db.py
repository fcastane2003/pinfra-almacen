import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("=" * 80)
print("VALIDACIÓN DEL BALANCE FINANCIERO - ANÁLISIS COMPLETO")
print("=" * 80)

# 1. FACTURAS
print("\n1. ANÁLISIS DE FACTURAS (ENTRADAS)")
print("-" * 80)
cursor.execute(
    "SELECT estado, COUNT(*) as cantidad, SUM(CAST(total AS REAL)) as total FROM facturas GROUP BY estado"
)
facturas = cursor.fetchall()
total_facturas_entradas = 0
for estado, cantidad, total in facturas:
    total = total or 0
    total_facturas_entradas += total
    print(f'  Estado "{estado}": {cantidad} facturas | Total: ${total:,.2f}')
print(f"\n  TOTAL FACTURAS (ENTRADAS): ${total_facturas_entradas:,.2f}")

# 2. REQUISICIONES POR ESTADO
print("\n2. REQUISICIONES POR ESTADO")
print("-" * 80)
cursor.execute("SELECT estado, COUNT(*) as cantidad FROM requisiciones GROUP BY estado")
requisiciones = cursor.fetchall()
for estado, cantidad in requisiciones:
    print(f'  Estado "{estado}": {cantidad} requisiciones')

# 3. TOTAL DE REQUISICIONES CON DETALLES
print("\n3. RESUMEN DE REQUISICIONES")
print("-" * 80)
cursor.execute(
    """
SELECT COUNT(DISTINCT r.id) as cantidad, 
       COUNT(rd.id) as total_items,
       SUM(CAST(rd.cantidad_entregada AS REAL)) as total_items_entregados
FROM requisiciones r
LEFT JOIN requisiciones_detalle rd ON r.id = rd.requisicion_id
"""
)
req_cantidad, items_cantidad, items_entregados = cursor.fetchone()
print(f"  Total requisiciones: {req_cantidad}")
print(f"  Total items: {items_cantidad}")
print(f"  Total items entregados: {items_entregados or 0}")

# 4. FACTURAS CON DETALLES
print("\n4. ANÁLISIS DE FACTURAS CON DETALLES")
print("-" * 80)
cursor.execute(
    """
SELECT SUM(CAST(monto AS REAL)) as total_por_monto,
       SUM(CAST(cantidad * precio_unitario AS REAL)) as total_por_calculo
FROM facturas_detalle
"""
)
total_facturas_monto, total_facturas_calc = cursor.fetchone()
print(f"  Total por campo monto: ${total_facturas_monto or 0:,.2f}")
print(f"  Total por cálculo (cantidad x precio): ${total_facturas_calc or 0:,.2f}")

# 5. BALANCE ACTUAL
print("\n5. BALANCE FINANCIERO ACTUAL")
print("-" * 80)
cursor.execute("SELECT SUM(CAST(total AS REAL)) FROM facturas")
total_entradas = cursor.fetchone()[0] or 0
print(f"  Total Entradas (Facturas): ${total_entradas:,.2f}")
print(f"  Total Salidas (sin cálculo de precio): Datos incompletos en BD")
print(f"  NOTA: Requisiciones no tienen precio_unitario registrado")

# 6. REQUISICIONES ENTREGADAS
print('\n6. REQUISICIONES CON ESTADO "RECIBIDA"')
print("-" * 80)
cursor.execute(
    """
SELECT COUNT(DISTINCT r.id) as cantidad,
       COUNT(rd.id) as total_items,
       SUM(CAST(rd.cantidad_entregada AS REAL)) as items_entregados
FROM requisiciones r
LEFT JOIN requisiciones_detalle rd ON r.id = rd.requisicion_id
WHERE r.estado IN ("Recibida", "recibida")
"""
)
req_recib, items_recib, items_entregados_recib = cursor.fetchone()
print(f'  Requisiciones "Recibida": {req_recib}')
print(f"  Total items en requisiciones: {items_recib}")
print(f"  Total items entregados: {items_entregados_recib or 0}")

# 7. DATOS DE FACTURAS COMPLETADAS
print('\n7. FACTURAS CON ESTADO "COMPLETADA"')
print("-" * 80)
cursor.execute(
    """
SELECT COUNT(*) as cantidad,
       SUM(CAST(total AS REAL)) as total
FROM facturas
WHERE estado IN ("Completada", "completada")
"""
)
fact_comp, total_fact_comp = cursor.fetchone()
print(f'  Facturas "Completada": {fact_comp}')
print(f"  Total: ${total_fact_comp or 0:,.2f}")

# 8. INFORMACIÓN SOBRE LA BD
print("\n8. ANÁLISIS DE ESTRUCTURA DE DATOS")
print("-" * 80)
print("  PROBLEMA IDENTIFICADO:")
print('  → requisiciones_detalle NO tiene columna "precio_unitario"')
print("  → Las cantidades están en: cantidad_solicitada, cantidad_entregada")
print("  → Para calcular montos, se necesitaría:")
print("    1. Unir con tabla productos")
print("    2. Obtener precio del producto")
print("    3. Multiplicar cantidad x precio")

# 9. INTEGRIDAD DE DATOS
print("\n9. VERIFICACIÓN DE INTEGRIDAD")
print("-" * 80)
cursor.execute("SELECT COUNT(*) FROM requisiciones_detalle")
total_req_detalles = cursor.fetchone()[0]
cursor.execute("SELECT COUNT(*) FROM facturas_detalle")
total_fact_detalles = cursor.fetchone()[0]
print(f"  Total detalles requisiciones: {total_req_detalles}")
print(f"  Total detalles facturas: {total_fact_detalles}")

conn.close()
print("\n" + "=" * 80)
print("VALIDACIÓN COMPLETADA")
print("=" * 80)
