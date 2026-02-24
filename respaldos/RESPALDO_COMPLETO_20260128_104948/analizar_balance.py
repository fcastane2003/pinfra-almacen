#!/usr/bin/env python3
import sqlite3

conn = sqlite3.connect("instance/almacen_pinfra.db")
cursor = conn.cursor()

print(f"ANÁLISIS DE BALANCE FINANCIERO")
print(f"=" * 70)

# 1. FACTURAS (Ingresos)
print(f"\n1. FACTURAS (Ingresos):")
cursor.execute("SELECT COUNT(*) FROM facturas")
total_facturas = cursor.fetchone()[0]
print(f"   Total facturas: {total_facturas}")

cursor.execute("SELECT SUM(total) as total FROM facturas")
total_fact = cursor.fetchone()[0] or 0
print(f"   Total en moneda: ${total_fact:,.2f}")

# 2. REQUISICIONES DETALLE (Egresos)
print(f"\n2. REQUISICIONES (Egresos):")
cursor.execute("SELECT COUNT(*) FROM requisiciones")
total_req = cursor.fetchone()[0]
print(f"   Total requisiciones: {total_req}")

# Calcular totales de requisiciones desde requisiciones_detalle + productos
cursor.execute(
    """
    SELECT SUM(rd.cantidad_entregada * p.costo_promedio) as total
    FROM requisiciones_detalle rd
    JOIN productos p ON rd.producto_id = p.id
"""
)
total_req_moneda = cursor.fetchone()[0] or 0
print(f"   Total en moneda: ${total_req_moneda:,.2f}")

# 3. BALANCE
print(f"\n3. BALANCE FINANCIERO:")
print(f"   Entradas (Facturas): ${total_fact:,.2f}")
print(f"   Salidas (Requisiciones): ${total_req_moneda:,.2f}")

balance = total_fact - total_req_moneda
if balance >= 0:
    print(f"   Balance (Positivo): +${balance:,.2f}")
else:
    print(f"   Balance (Negativo): -${abs(balance):,.2f}")

# 4. Desglose por estado
print(f"\n4. DESGLOSE REQUISICIONES POR ESTADO:")
cursor.execute(
    """
    SELECT r.estado, COUNT(*) as cantidad, 
           COALESCE(SUM(rd.cantidad_entregada * p.costo_promedio), 0) as total
    FROM requisiciones r
    LEFT JOIN requisiciones_detalle rd ON r.id = rd.requisicion_id
    LEFT JOIN productos p ON rd.producto_id = p.id
    GROUP BY r.estado
    ORDER BY r.estado
"""
)

for row in cursor.fetchall():
    estado, cantidad, total = row
    print(f"   {estado}: {cantidad} (${total:,.2f})")

conn.close()
print(f"\n" + "=" * 70)
print(f"ANÁLISIS COMPLETADO")
