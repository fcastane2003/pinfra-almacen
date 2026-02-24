#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para buscar dónde están las 2 botellas adicionales (PROD-002)
Análisis completo del flujo de Órdenes de Compra -> Requisiciones -> Inventario
"""

import sqlite3
import sys
from datetime import datetime


def buscar_botellas_adicionales():
    """Busca las 2 botellas adicionales que faltan"""

    conn = sqlite3.connect("almacen.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    print("=" * 80)
    print("BÚSQUEDA DE 2 BOTELLAS ADICIONALES (PROD-002)")
    print("=" * 80)

    # 1. TODAS LAS ÓRDENES DE COMPRA PARA PROD-002
    print("\n1. TODAS LAS ÓRDENES DE COMPRA - PROD-002")
    print("-" * 80)
    cursor.execute(
        """
        SELECT 
            oc.numero_orden,
            oc.numero_factura,
            ocd.producto_id,
            ocd.cantidad_solicitada as cantidad_facturada,
            ocd.cantidad_recibida,
            oc.estado,
            oc.fecha_creacion
        FROM ordenes_compra oc
        JOIN ordenes_compra_detalle ocd ON oc.id = ocd.orden_compra_id
        WHERE ocd.producto_id = 'PROD-002'
        ORDER BY oc.fecha_creacion, oc.numero_orden
    """
    )

    ordenes = cursor.fetchall()
    total_facturado = 0
    total_recibido = 0

    print(
        f"{'Orden':<15} {'Factura':<15} {'Facturado':<12} {'Recibido':<12} {'Estado':<15} {'Fecha':<12}"
    )
    print("-" * 80)

    for orden in ordenes:
        print(
            f"{orden['numero_orden']:<15} {orden['numero_factura']:<15} "
            f"{orden['cantidad_facturada']:<12} {orden['cantidad_recibida']:<12} "
            f"{orden['estado']:<15} {orden['fecha_creacion'][:10]}"
        )
        total_facturado += orden["cantidad_facturada"]
        total_recibido += orden["cantidad_recibida"]

    print("-" * 80)
    print(f"{'TOTAL':<15} {'':<15} {total_facturado:<12} {total_recibido:<12}")

    # 2. TODAS LAS REQUISICIONES PARA PROD-002
    print("\n2. TODAS LAS REQUISICIONES - PROD-002")
    print("-" * 80)
    cursor.execute(
        """
        SELECT 
            r.numero_requisicion,
            rd.cantidad_solicitada,
            rd.cantidad_entregada,
            r.estado,
            r.fecha_creacion
        FROM requisiciones r
        JOIN requisicion_detalle rd ON r.id = rd.requisicion_id
        WHERE rd.producto_id = 'PROD-002'
        ORDER BY r.fecha_creacion, r.numero_requisicion
    """
    )

    requisiciones = cursor.fetchall()
    total_solicitado = 0
    total_entregado = 0

    print(
        f"{'Requisición':<15} {'Solicitado':<12} {'Entregado':<12} {'Estado':<15} {'Fecha':<12}"
    )
    print("-" * 80)

    for req in requisiciones:
        print(
            f"{req['numero_requisicion']:<15} {req['cantidad_solicitada']:<12} "
            f"{req['cantidad_entregada']:<12} {req['estado']:<15} {req['fecha_creacion'][:10]}"
        )
        total_solicitado += req["cantidad_solicitada"]
        total_entregado += req["cantidad_entregada"]

    print("-" * 80)
    print(f"{'TOTAL':<15} {total_solicitado:<12} {total_entregado:<12}")

    # 3. BALANCE ACTUAL EN INVENTARIO
    print("\n3. BALANCE ACTUAL EN INVENTARIO")
    print("-" * 80)
    cursor.execute(
        """
        SELECT 
            p.codigo,
            p.nombre,
            ps.cantidad_actual,
            ps.cantidad_minima,
            ps.cantidad_maxima
        FROM productos p
        LEFT JOIN producto_stock ps ON p.id = ps.producto_id
        WHERE p.codigo = 'PROD-002'
    """
    )

    stock = cursor.fetchone()
    if stock:
        print(f"Producto: {stock['codigo']} - {stock['nombre']}")
        print(f"Stock Actual: {stock['cantidad_actual']}")
        print(f"Stock Mínimo: {stock['cantidad_minima']}")
        print(f"Stock Máximo: {stock['cantidad_maxima']}")

    # 4. ANÁLISIS MATEMÁTICO
    print("\n4. ANÁLISIS MATEMÁTICO DEL FLUJO")
    print("-" * 80)

    cantidad_inventario = stock["cantidad_actual"] if stock else 0

    print(f"Órdenes Recibidas:        {total_recibido} unidades")
    print(f"Requisiciones Entregadas: {total_entregado} unidades")
    print(f"Inventario Actual:        {cantidad_inventario} unidades")
    print()

    diferencia_esperado = total_recibido - total_entregado
    diferencia_real = cantidad_inventario - total_entregado

    print(
        f"Cálculo Esperado: {total_recibido} - {total_entregado} = {diferencia_esperado}"
    )
    print(f"Inventario Real:  {cantidad_inventario}")
    print()

    if cantidad_inventario > diferencia_esperado:
        extra = cantidad_inventario - diferencia_esperado
        print(f"⚠️  EXTRA en inventario: {extra} botellas")
    elif cantidad_inventario < diferencia_esperado:
        falta = diferencia_esperado - cantidad_inventario
        print(f"❌ FALTAN en inventario: {falta} botellas")
    else:
        print(f"✓ Balance CORRECTO")

    # 5. BÚSQUEDA DETALLADA EN MOVIMIENTOS
    print("\n5. BÚSQUEDA DETALLADA DE MOVIMIENTOS")
    print("-" * 80)

    # Buscar en historial de cambios de estado
    cursor.execute(
        """
        SELECT 
            'OrdenCompra' as tipo,
            oc.numero_orden as numero,
            oc.numero_factura as referencia,
            ocd.cantidad_recibida as cantidad,
            oc.estado,
            oc.fecha_creacion as fecha
        FROM ordenes_compra oc
        JOIN ordenes_compra_detalle ocd ON oc.id = ocd.orden_compra_id
        WHERE ocd.producto_id = 'PROD-002'
        
        UNION ALL
        
        SELECT 
            'Requisición' as tipo,
            r.numero_requisicion as numero,
            '' as referencia,
            rd.cantidad_entregada as cantidad,
            r.estado,
            r.fecha_creacion as fecha
        FROM requisiciones r
        JOIN requisicion_detalle rd ON r.id = rd.requisicion_id
        WHERE rd.producto_id = 'PROD-002'
        
        ORDER BY fecha, tipo
    """
    )

    movimientos = cursor.fetchall()

    print(
        f"{'Tipo':<15} {'Número':<15} {'Referencia':<15} {'Cantidad':<10} {'Estado':<15} {'Fecha':<12}"
    )
    print("-" * 80)

    saldo_acumulado = 0
    for mov in movimientos:
        if mov["tipo"] == "OrdenCompra":
            saldo_acumulado += mov["cantidad"]
            print(
                f"{mov['tipo']:<15} {mov['numero']:<15} {mov['referencia']:<15} "
                f"+{mov['cantidad']:<9} {mov['estado']:<15} {mov['fecha'][:10]} → Saldo: {saldo_acumulado}"
            )
        else:
            saldo_acumulado -= mov["cantidad"]
            print(
                f"{mov['tipo']:<15} {mov['numero']:<15} {mov['referencia']:<15} "
                f"-{mov['cantidad']:<9} {mov['estado']:<15} {mov['fecha'][:10]} → Saldo: {saldo_acumulado}"
            )

    print("-" * 80)
    print(f"Saldo Final Esperado: {saldo_acumulado}")
    print(f"Saldo Real en BD:     {cantidad_inventario}")

    # 6. RESUMEN Y RECOMENDACIONES
    print("\n6. RESUMEN Y RECOMENDACIONES")
    print("-" * 80)

    if total_recibido == 5:
        print("✓ Se recibieron 5 botellas en Órdenes de Compra")
    else:
        print(f"⚠️  Se recibieron {total_recibido} botellas (se esperaban 5)")

    if cantidad_inventario == 3:
        print("✓ Hay 3 botellas en inventario (correcto)")
    else:
        print(f"⚠️  Hay {cantidad_inventario} botellas en inventario (se esperaban 3)")

    if total_entregado == 2:
        print("✓ Se entregaron 2 botellas en Requisiciones")
    else:
        print(f"⚠️  Se entregaron {total_entregado} botellas (se esperaban 2)")

    # BÚSQUEDA DE LAS 2 BOTELLAS FALTANTES
    print("\n7. BÚSQUEDA DE LAS 2 BOTELLAS ADICIONALES")
    print("-" * 80)

    if total_recibido == 3:  # Si solo se recibieron 3 en vez de 5
        print("❌ PROBLEMA: Solo se recibieron 3 botellas en Órdenes de Compra")
        print("   Las 2 botellas FALTAN en las Órdenes de Compra")
        print()
        print("RECOMENDACIÓN:")
        print("1. Cambiar OC-INICIAL de 5 a 3 botellas (inventario base real)")
        print("   O")
        print(
            "2. Crear OC adicional con 2 botellas para completar la cantidad esperada"
        )

    elif total_recibido == 5:
        if cantidad_inventario < 3:
            print(
                f"⚠️  Se recibieron 5 botellas pero hay solo {cantidad_inventario} en inventario"
            )
            falta = 3 - cantidad_inventario
            print(
                f"   FALTAN {falta} botellas en el inventario (pueden estar en tránsito o mal registradas)"
            )
        else:
            print(
                "✓ El flujo es correcto: 5 recibidas - 2 entregadas = 3 en inventario"
            )

    conn.close()


if __name__ == "__main__":
    try:
        buscar_botellas_adicionales()
    except Exception as e:
        print(f"❌ Error: {e}", file=sys.stderr)
        sys.exit(1)
