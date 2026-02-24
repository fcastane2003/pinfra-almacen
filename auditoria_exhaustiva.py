#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AUDITORIA EXHAUSTIVA Y COMPLETA
Verifica todos los módulos y reportes
"""

import sqlite3
import os
from datetime import datetime

db_path = os.path.join("instance", "almacen_pinfra.db")
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

print("=" * 130)
print("AUDITORIA EXHAUSTIVA Y COMPLETA DE TODOS LOS MODULOS")
print("=" * 130)
print(f"\nFecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

with open("auditoria_exhaustiva.txt", "w", encoding="utf-8") as f:
    f.write("=" * 130 + "\n")
    f.write("AUDITORIA EXHAUSTIVA Y COMPLETA DE TODOS LOS MODULOS\n")
    f.write("=" * 130 + "\n")
    f.write(f"\nFecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")

    # 1. ANALISIS DE PRODUCTOS
    print("1. MODULO DE PRODUCTOS")
    print("-" * 130)
    f.write("1. MODULO DE PRODUCTOS\n")
    f.write("-" * 130 + "\n")

    cursor.execute("SELECT COUNT(*) as total FROM productos WHERE activo = 1")
    total_productos = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) as total FROM productos WHERE activo = 0")
    productos_inactivos = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) as total FROM productos WHERE stock_actual < 0")
    productos_negativos = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) as total FROM productos WHERE stock_actual = 0")
    productos_cero = cursor.fetchone()["total"]

    print(f"  Total de productos activos: {total_productos}")
    print(f"  Productos inactivos: {productos_inactivos}")
    print(f"  Productos con stock negativo: {productos_negativos}")
    print(f"  Productos con stock cero: {productos_cero}")

    f.write(f"  Total de productos activos: {total_productos}\n")
    f.write(f"  Productos inactivos: {productos_inactivos}\n")
    f.write(f"  Productos con stock negativo: {productos_negativos}\n")
    f.write(f"  Productos con stock cero: {productos_cero}\n")

    # 2. ANALISIS DE ORDENES DE COMPRA
    print("\n2. MODULO DE ORDENES DE COMPRA")
    print("-" * 130)
    f.write("\n2. MODULO DE ORDENES DE COMPRA\n")
    f.write("-" * 130 + "\n")

    cursor.execute(
        """
        SELECT numero, COUNT(*) as items, SUM(total) as total_monto
        FROM ordenes_compra
        GROUP BY numero
        ORDER BY numero
    """
    )

    oc_data = cursor.fetchall()
    total_oc_monto = 0

    for oc in oc_data:
        print(
            f"  {oc['numero']:<20} Items: {oc['items']:<5} Monto: ${oc['total_monto']:>12,.2f}"
        )
        f.write(
            f"  {oc['numero']:<20} Items: {oc['items']:<5} Monto: ${oc['total_monto']:>12,.2f}\n"
        )
        total_oc_monto += oc["total_monto"]

    print(f"  {'TOTAL':<20} {'':5} Monto: ${total_oc_monto:>12,.2f}")
    f.write(f"  {'TOTAL':<20} {'':5} Monto: ${total_oc_monto:>12,.2f}\n")

    # 3. ANALISIS DE REQUISICIONES
    print("\n3. MODULO DE REQUISICIONES")
    print("-" * 130)
    f.write("\n3. MODULO DE REQUISICIONES\n")
    f.write("-" * 130 + "\n")

    cursor.execute(
        "SELECT COUNT(*) as total FROM requisiciones WHERE estado IN ('Entregada', 'Completada')"
    )
    req_completadas = cursor.fetchone()["total"]

    cursor.execute(
        "SELECT COUNT(*) as total FROM requisiciones WHERE estado NOT IN ('Entregada', 'Completada')"
    )
    req_pendientes = cursor.fetchone()["total"]

    cursor.execute(
        """
        SELECT COALESCE(SUM(rd.cantidad_entregada), 0) as total_entregadas,
               COALESCE(SUM(rd.cantidad_solicitada), 0) as total_solicitadas
        FROM requisiciones_detalle rd
        JOIN requisiciones r ON r.id = rd.requisicion_id
        WHERE r.estado IN ('Entregada', 'Completada')
    """
    )
    req_stats = cursor.fetchone()

    print(f"  Requisiciones completadas: {req_completadas}")
    print(f"  Requisiciones pendientes: {req_pendientes}")
    print(f"  Total cantidad entregada: {req_stats['total_entregadas']:.0f} unidades")
    print(f"  Total cantidad solicitada: {req_stats['total_solicitadas']:.0f} unidades")

    f.write(f"  Requisiciones completadas: {req_completadas}\n")
    f.write(f"  Requisiciones pendientes: {req_pendientes}\n")
    f.write(
        f"  Total cantidad entregada: {req_stats['total_entregadas']:.0f} unidades\n"
    )
    f.write(
        f"  Total cantidad solicitada: {req_stats['total_solicitadas']:.0f} unidades\n"
    )

    # 4. BALANCE GENERAL
    print("\n4. BALANCE GENERAL DE INVENTARIO")
    print("-" * 130)
    f.write("\n4. BALANCE GENERAL DE INVENTARIO\n")
    f.write("-" * 130 + "\n")

    cursor.execute(
        """
        SELECT 
            (SELECT COALESCE(SUM(ocd.cantidad), 0) FROM ordenes_compra_detalle ocd 
             JOIN ordenes_compra oc ON oc.id = ocd.orden_compra_id WHERE oc.numero = 'OC-INICIAL') as oc_inicial,
            (SELECT COALESCE(SUM(ocd.cantidad), 0) FROM ordenes_compra_detalle ocd 
             JOIN ordenes_compra oc ON oc.id = ocd.orden_compra_id WHERE oc.numero != 'OC-INICIAL') as otras_oc,
            (SELECT COALESCE(SUM(rd.cantidad_entregada), 0) FROM requisiciones_detalle rd) as requisiciones,
            (SELECT COALESCE(SUM(stock_actual), 0) FROM productos WHERE activo = 1) as stock_real
    """
    )

    balance = cursor.fetchone()
    calculado = balance["oc_inicial"] + balance["otras_oc"] - balance["requisiciones"]
    diferencia = balance["stock_real"] - calculado

    print(f"  OC-INICIAL (Inventario Base): {balance['oc_inicial']:.0f} unidades")
    print(f"  Otras OC (Compras posteriores): {balance['otras_oc']:.0f} unidades")
    print(f"  Requisiciones Entregadas: {balance['requisiciones']:.0f} unidades")
    print(f"  Stock Calculado: {calculado:.0f} unidades")
    print(f"  Stock Real en BD: {balance['stock_real']:.0f} unidades")
    print(f"  Diferencia: {diferencia:.0f} unidades")

    f.write(f"  OC-INICIAL (Inventario Base): {balance['oc_inicial']:.0f} unidades\n")
    f.write(f"  Otras OC (Compras posteriores): {balance['otras_oc']:.0f} unidades\n")
    f.write(f"  Requisiciones Entregadas: {balance['requisiciones']:.0f} unidades\n")
    f.write(f"  Stock Calculado: {calculado:.0f} unidades\n")
    f.write(f"  Stock Real en BD: {balance['stock_real']:.0f} unidades\n")
    f.write(f"  Diferencia: {diferencia:.0f} unidades\n")

    if abs(diferencia) < 0.01:
        print(f"  ESTADO: OK - Balance verificado")
        f.write(f"  ESTADO: OK - Balance verificado\n")
    else:
        print(f"  ESTADO: ERROR - Discrepancia detectada")
        f.write(f"  ESTADO: ERROR - Discrepancia detectada\n")

    # 5. PRODUCTOS CON PROBLEMAS
    print("\n5. PRODUCTOS CON POSIBLES PROBLEMAS")
    print("-" * 130)
    f.write("\n5. PRODUCTOS CON POSIBLES PROBLEMAS\n")
    f.write("-" * 130 + "\n")

    # Productos con stock negativo
    cursor.execute(
        """
        SELECT sku, nombre, stock_actual
        FROM productos
        WHERE activo = 1 AND stock_actual < 0
        ORDER BY stock_actual
    """
    )

    negativos = cursor.fetchall()
    if negativos:
        print(f"\n  a) STOCK NEGATIVO ({len(negativos)} productos):")
        f.write(f"\n  a) STOCK NEGATIVO ({len(negativos)} productos):\n")
        for prod in negativos[:20]:  # Mostrar primeros 20
            print(
                f"     {prod['sku']:<15} {prod['nombre'][:50]:<50} Stock: {prod['stock_actual']:.0f}"
            )
            f.write(
                f"     {prod['sku']:<15} {prod['nombre'][:50]:<50} Stock: {prod['stock_actual']:.0f}\n"
            )
        if len(negativos) > 20:
            print(f"     ... y {len(negativos) - 20} más")
            f.write(f"     ... y {len(negativos) - 20} más\n")

    # Productos sin OC-INICIAL
    cursor.execute(
        """
        SELECT p.sku, p.nombre, p.stock_actual
        FROM productos p
        WHERE p.activo = 1
        AND NOT EXISTS (
            SELECT 1 FROM ordenes_compra_detalle ocd
            JOIN ordenes_compra oc ON oc.id = ocd.orden_compra_id
            WHERE oc.numero = 'OC-INICIAL' AND ocd.producto_id = p.id
        )
    """
    )

    sin_oc = cursor.fetchall()
    if sin_oc:
        print(f"\n  b) SIN OC-INICIAL ({len(sin_oc)} productos):")
        f.write(f"\n  b) SIN OC-INICIAL ({len(sin_oc)} productos):\n")
        for prod in sin_oc[:10]:
            print(
                f"     {prod['sku']:<15} {prod['nombre'][:50]:<50} Stock: {prod['stock_actual']:.0f}"
            )
            f.write(
                f"     {prod['sku']:<15} {prod['nombre'][:50]:<50} Stock: {prod['stock_actual']:.0f}\n"
            )

    # Productos con discrepancias
    print(f"\n  c) DISCREPANCIAS EN BALANCE:")
    f.write(f"\n  c) DISCREPANCIAS EN BALANCE:\n")

    cursor.execute(
        """
        SELECT 
            p.sku, p.nombre, p.stock_actual,
            COALESCE(SUM(CASE WHEN oc.numero = 'OC-INICIAL' THEN ocd.cantidad ELSE 0 END), 0) as oc_inicial,
            COALESCE((
                SELECT SUM(ocd.cantidad) 
                FROM ordenes_compra_detalle ocd
                JOIN ordenes_compra oc ON oc.id = ocd.orden_compra_id
                WHERE oc.numero != 'OC-INICIAL' AND ocd.producto_id = p.id
            ), 0) as otras_oc,
            COALESCE((
                SELECT SUM(rd.cantidad_entregada) 
                FROM requisiciones_detalle rd 
                WHERE rd.producto_id = p.id
            ), 0) as requisiciones
        FROM productos p
        LEFT JOIN ordenes_compra oc ON oc.numero = 'OC-INICIAL'
        LEFT JOIN ordenes_compra_detalle ocd ON oc.id = ocd.orden_compra_id AND ocd.producto_id = p.id
        WHERE p.activo = 1
        GROUP BY p.id, p.sku, p.nombre, p.stock_actual
    """
    )

    productos = cursor.fetchall()
    discrepancias = []

    for prod in productos:
        calculado = prod["oc_inicial"] + prod["otras_oc"] - prod["requisiciones"]
        if abs(calculado - prod["stock_actual"]) > 0.01:
            discrepancias.append(
                {
                    "sku": prod["sku"],
                    "nombre": prod["nombre"],
                    "calculado": calculado,
                    "real": prod["stock_actual"],
                    "diferencia": prod["stock_actual"] - calculado,
                }
            )

    if discrepancias:
        print(f"     Encontradas {len(discrepancias)} discrepancias")
        f.write(f"     Encontradas {len(discrepancias)} discrepancias\n")
        for prod in sorted(
            discrepancias, key=lambda x: abs(x["diferencia"]), reverse=True
        )[:10]:
            print(
                f"     {prod['sku']:<15} {prod['nombre'][:40]:<40} Diferencia: {prod['diferencia']:.0f}"
            )
            f.write(
                f"     {prod['sku']:<15} {prod['nombre'][:40]:<40} Diferencia: {prod['diferencia']:.0f}\n"
            )
    else:
        print(f"     No hay discrepancias detectadas")
        f.write(f"     No hay discrepancias detectadas\n")

    # 6. VALOR DE INVENTARIO
    print("\n6. ANALISIS DE VALOR DE INVENTARIO")
    print("-" * 130)
    f.write("\n6. ANALISIS DE VALOR DE INVENTARIO\n")
    f.write("-" * 130 + "\n")

    cursor.execute(
        """
        SELECT 
            SUM(CASE WHEN stock_actual > 0 THEN stock_actual * costo_unitario ELSE 0 END) as valor_positivo,
            SUM(CASE WHEN stock_actual < 0 THEN stock_actual * costo_unitario ELSE 0 END) as valor_negativo,
            SUM(stock_actual * costo_unitario) as valor_neto
        FROM productos
        WHERE activo = 1
    """
    )

    valores = cursor.fetchone()

    print(f"  Valor de inventario positivo: ${valores['valor_positivo']:,.2f}")
    print(f"  Valor de deuda por stock negativo: ${valores['valor_negativo']:,.2f}")
    print(f"  Valor neto de inventario: ${valores['valor_neto']:,.2f}")

    f.write(f"  Valor de inventario positivo: ${valores['valor_positivo']:,.2f}\n")
    f.write(f"  Valor de deuda por stock negativo: ${valores['valor_negativo']:,.2f}\n")
    f.write(f"  Valor neto de inventario: ${valores['valor_neto']:,.2f}\n")

    # 7. RECOMENDACIONES
    print("\n7. RECOMENDACIONES Y SIGUIENTES PASOS")
    print("-" * 130)
    f.write("\n7. RECOMENDACIONES Y SIGUIENTES PASOS\n")
    f.write("-" * 130 + "\n")

    recomendaciones = []

    if productos_negativos > 0:
        recomendaciones.append(
            f"  - Investigar {productos_negativos} productos con stock negativo"
        )

    if len(sin_oc) > 0:
        recomendaciones.append(
            f"  - Crear OC-INICIAL para {len(sin_oc)} productos sin ella"
        )

    if len(discrepancias) > 0:
        recomendaciones.append(
            f"  - Resolver {len(discrepancias)} discrepancias encontradas"
        )

    if abs(diferencia) > 0.01:
        recomendaciones.append(
            f"  - Revisar diferencia de {abs(diferencia):.0f} unidades en balance total"
        )

    if not recomendaciones:
        recomendaciones.append("  - Sistema en orden. Mantener auditorías regulares")

    for rec in recomendaciones:
        print(rec)
        f.write(rec + "\n")

    print("\n" + "=" * 130)
    f.write("\n" + "=" * 130 + "\n")
    print(f"FIN DE AUDITORIA - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    f.write(f"FIN DE AUDITORIA - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    print("=" * 130)
    f.write("=" * 130 + "\n")

print(f"\n[OK] Auditoría guardada en: auditoria_exhaustiva.txt")

conn.close()
