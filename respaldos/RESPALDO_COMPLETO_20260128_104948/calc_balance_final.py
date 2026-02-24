import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print("=" * 80)
print("CÁLCULO EXACTO DEL BALANCE FINANCIERO")
print("=" * 80)

# 1. FACTURAS
print("\n1. FACTURAS COMPLETADAS")
print("-" * 80)
cursor.execute(
    "SELECT SUM(CAST(total AS REAL)), COUNT(*) FROM facturas WHERE estado = 'Completada'"
)
total_facturas, cant_facturas = cursor.fetchone()
total_facturas = total_facturas or 0
print(f"  Cantidad: {cant_facturas}")
print(f"  Total: ${total_facturas:,.2f}")

# 2. REQUISICIONES
print("\n2. REQUISICIONES (Cálculo detallado)")
print("-" * 80)

# Obtener todos los detalles
cursor.execute(
    """
SELECT rd.requisicion_id, rd.producto_id, 
       CAST(COALESCE(rd.cantidad_entregada, rd.cantidad_solicitada, 0) AS REAL) as cantidad,
       p.costo_promedio, p.costo_unitario
FROM requisiciones_detalle rd
JOIN productos p ON rd.producto_id = p.id
WHERE rd.requisicion_id IN (
    SELECT id FROM requisiciones 
    WHERE estado IN ("Recibida", "recibida", "Entregada", "entregada", "Completada", "completada")
)
"""
)

detalles = cursor.fetchall()
total_requisiciones = 0

print(f"  Total items a procesar: {len(detalles)}")

for req_id, prod_id, cantidad, costo_prom, costo_unit in detalles:
    costo = float(costo_prom or costo_unit or 0)
    monto = cantidad * costo
    total_requisiciones += monto

print(f"  Total requisiciones: ${total_requisiciones:,.2f}")

# 3. BALANCE
print("\n3. BALANCE FINANCIERO")
print("-" * 80)
balance = total_facturas - total_requisiciones
print(f"  Entradas:   ${total_facturas:,.2f}")
print(f"  Salidas:    ${total_requisiciones:,.2f}")
print(f"  BALANCE:    ${balance:,.2f}")

# 4. SOLO RECIBIDA
print("\n4. SOLO REQUISICIONES 'RECIBIDA'")
print("-" * 80)

cursor.execute(
    """
SELECT COUNT(DISTINCT req_id)
FROM (
    SELECT DISTINCT r.id as req_id FROM requisiciones r
    WHERE r.estado IN ("Recibida", "recibida")
)
"""
)
cant_recibida = cursor.fetchone()[0]

cursor.execute(
    """
SELECT rd.requisicion_id, rd.producto_id, 
       CAST(COALESCE(rd.cantidad_entregada, rd.cantidad_solicitada, 0) AS REAL) as cantidad,
       p.costo_promedio, p.costo_unitario
FROM requisiciones_detalle rd
JOIN productos p ON rd.producto_id = p.id
WHERE rd.requisicion_id IN (
    SELECT id FROM requisiciones 
    WHERE estado IN ("Recibida", "recibida")
)
"""
)

detalles_recibida = cursor.fetchall()
total_recibida = 0

for req_id, prod_id, cantidad, costo_prom, costo_unit in detalles_recibida:
    costo = float(costo_prom or costo_unit or 0)
    monto = cantidad * costo
    total_recibida += monto

print(f"  Cantidad: {cant_recibida}")
print(f"  Total: ${total_recibida:,.2f}")

# 5. BALANCE CON SOLO RECIBIDA
print("\n5. BALANCE CON SOLO REQUISICIONES 'RECIBIDA'")
print("-" * 80)
balance_recibida = total_facturas - total_recibida
print(f"  Entradas:   ${total_facturas:,.2f}")
print(f"  Salidas:    ${total_recibida:,.2f}")
print(f"  BALANCE:    ${balance_recibida:,.2f}")

conn.close()
print("\n" + "=" * 80)
