#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AUDITORIA COMPLETA DE INVENTARIO
Verifica que todos los productos esten correctamente balanceados
"""

import sqlite3
import os
from datetime import datetime

db_path = os.path.join("instance", "almacen_pinfra.db")
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

print("=" * 120)
print(
    "AUDITORIA COMPLETA DE INVENTARIO - " + datetime.now().strftime("%Y-%m-%d %H:%M:%S")
)
print("=" * 120)

# 1. Estadisticas generales
cursor.execute(
    """
    SELECT 
        COUNT(*) as total_productos,
        SUM(COALESCE(stock_actual, 0)) as stock_total_actual,
        SUM(COALESCE(costo_unitario * stock_actual, 0)) as valor_inventario_total
    FROM productos
    WHERE activo = 1
"""
)

stats = cursor.fetchone()
print(f"\n1. ESTADISTICAS GENERALES")
print("-" * 120)
print(f"   Total de productos activos: {stats['total_productos']}")
print(f"   Stock total en bodega: {stats['stock_total_actual']:.0f} unidades")
print(f"   Valor total del inventario: ${stats['valor_inventario_total']:,.2f}")

# 2. Detalles por producto
print(f"\n2. DETALLES POR PRODUCTO")
print("-" * 120)

cursor.execute(
    """
    SELECT 
        p.id, p.sku, p.nombre, p.stock_actual, p.costo_unitario,
        COALESCE(SUM(CASE WHEN oc.numero = 'OC-INICIAL' THEN ocd.cantidad ELSE 0 END), 0) as oc_inicial,
        COALESCE((
            SELECT SUM(rd.cantidad_entregada) 
            FROM requisiciones_detalle rd 
            WHERE rd.producto_id = p.id
        ), 0) as total_entregado,
        COALESCE(SUM(CASE WHEN oc.numero = 'OC-INICIAL' THEN ocd.cantidad ELSE 0 END), 0) - 
        COALESCE((
            SELECT SUM(rd.cantidad_entregada) 
            FROM requisiciones_detalle rd 
            WHERE rd.producto_id = p.id
        ), 0) as balance_calculado
    FROM productos p
    LEFT JOIN ordenes_compra oc ON oc.numero = 'OC-INICIAL'
    LEFT JOIN ordenes_compra_detalle ocd ON oc.id = ocd.orden_compra_id AND ocd.producto_id = p.id
    WHERE p.activo = 1
    GROUP BY p.id, p.sku, p.nombre, p.stock_actual, p.costo_unitario
    ORDER BY p.sku
"""
)

productos = cursor.fetchall()

print(
    f"{'SKU':<15} {'Nombre':<40} {'OC-INI':<10} {'Entregado':<12} {'Balance':<10} {'Stock':<10} {'Estado':<10}"
)
print("-" * 120)

productos_correctos = 0
productos_incorrectos = 0

for prod in productos:
    balance = prod["balance_calculado"]
    stock = prod["stock_actual"]

    estado = "OK" if abs(balance - stock) < 0.01 else "ERROR"

    if estado == "OK":
        productos_correctos += 1
    else:
        productos_incorrectos += 1

    print(
        f"{prod['sku']:<15} {prod['nombre'][:40]:<40} {prod['oc_inicial']:<10.0f} {prod['total_entregado']:<12.0f} {balance:<10.0f} {stock:<10.0f} {estado:<10}"
    )

# 3. Resumen de auditoría
print(f"\n3. RESUMEN DE AUDITORIA")
print("-" * 120)
print(f"Productos balanceados correctamente: {productos_correctos}/{len(productos)}")
print(f"Productos con discrepancias: {productos_incorrectos}/{len(productos)}")

if productos_incorrectos == 0:
    print(
        f"\n[OK] AUDITORIA EXITOSA - TODOS LOS PRODUCTOS ESTAN CORRECTAMENTE BALANCEADOS"
    )
    print(f"Fecha de auditoria: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
else:
    print(f"\n[ALERTA] Se encontraron {productos_incorrectos} discrepancias")

# 4. Movimientos totales
print(f"\n4. RESUMEN DE MOVIMIENTOS")
print("-" * 120)

cursor.execute(
    """
    SELECT 
        (SELECT COALESCE(SUM(ocd.cantidad), 0) FROM ordenes_compra_detalle ocd 
         JOIN ordenes_compra oc ON oc.id = ocd.orden_compra_id WHERE oc.numero = 'OC-INICIAL') as total_recibido,
        (SELECT COALESCE(SUM(rd.cantidad_entregada), 0) FROM requisiciones_detalle rd) as total_entregado
"""
)

movimientos = cursor.fetchone()

print(f"Total recibido (OC-INICIAL): {movimientos['total_recibido']:.0f} unidades")
print(f"Total entregado (Requisiciones): {movimientos['total_entregado']:.0f} unidades")
print(
    f"Saldo en bodega (Calculado): {movimientos['total_recibido'] - movimientos['total_entregado']:.0f} unidades"
)
print(f"Saldo en bodega (Reportado): {stats['stock_total_actual']:.0f} unidades")

if (
    abs(
        movimientos["total_recibido"]
        - movimientos["total_entregado"]
        - stats["stock_total_actual"]
    )
    < 0.01
):
    print("\n[OK] El saldo reportado coincide con el balance calculado")
else:
    print("\n[ALERTA] Discrepancia entre saldo calculado y reportado")

# 5. Productos con stock negativo
print(f"\n5. PRODUCTOS CON STOCK NEGATIVO O CERO")
print("-" * 120)

cursor.execute(
    """
    SELECT sku, nombre, stock_actual
    FROM productos
    WHERE activo = 1 AND stock_actual <= 0
    ORDER BY stock_actual, sku
"""
)

negativos = cursor.fetchall()

if negativos:
    print(f"Encontrados {len(negativos)} productos:\n")
    for prod in negativos:
        print(
            f"  {prod['sku']:<15} {prod['nombre'][:50]:<50} Stock: {prod['stock_actual']:.0f}"
        )
else:
    print("No hay productos con stock negativo o cero")

# 6. Productos con mayor valor en inventario
print(f"\n6. PRODUCTOS CON MAYOR VALOR EN INVENTARIO (Top 10)")
print("-" * 120)

cursor.execute(
    """
    SELECT 
        sku, nombre, stock_actual, costo_unitario,
        (stock_actual * costo_unitario) as valor_total
    FROM productos
    WHERE activo = 1
    ORDER BY (stock_actual * costo_unitario) DESC
    LIMIT 10
"""
)

top_valor = cursor.fetchall()

print(
    f"{'SKU':<15} {'Nombre':<40} {'Stock':<10} {'Costo Unit':<15} {'Valor Total':<15}"
)
print("-" * 120)

for prod in top_valor:
    print(
        f"{prod['sku']:<15} {prod['nombre'][:40]:<40} {prod['stock_actual']:<10.0f} ${prod['costo_unitario']:<14,.2f} ${prod['valor_total']:<14,.2f}"
    )

# 7. Productos con mayor cantidad en stock
print(f"\n7. PRODUCTOS CON MAYOR CANTIDAD EN STOCK (Top 10)")
print("-" * 120)

cursor.execute(
    """
    SELECT 
        sku, nombre, stock_actual, costo_unitario,
        (stock_actual * costo_unitario) as valor_total
    FROM productos
    WHERE activo = 1
    ORDER BY stock_actual DESC
    LIMIT 10
"""
)

top_cantidad = cursor.fetchall()

print(
    f"{'SKU':<15} {'Nombre':<40} {'Stock':<10} {'Costo Unit':<15} {'Valor Total':<15}"
)
print("-" * 120)

for prod in top_cantidad:
    print(
        f"{prod['sku']:<15} {prod['nombre'][:40]:<40} {prod['stock_actual']:<10.0f} ${prod['costo_unitario']:<14,.2f} ${prod['valor_total']:<14,.2f}"
    )

print(f"\n" + "=" * 120)
print(f"FIN DE AUDITORIA - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("=" * 120)

conn.close()
