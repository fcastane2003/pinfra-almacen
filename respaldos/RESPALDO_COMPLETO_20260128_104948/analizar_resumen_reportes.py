#!/usr/bin/env python3
"""
Script para analizar datos del Resumen General en Reportes
Valida cada uno de los 8 puntos
"""

from src.models import db
from src.models.inventario import Producto, MovimientoInventario
from src.models.compras import Orden, Factura
from src.models.requisiciones import Requisicion, RequisicionDetalle
from src.models.usuarios import Usuario
from sqlalchemy import func
import json


def analizar_resumen():
    print("=" * 80)
    print("ANÁLISIS DETALLADO - RESUMEN GENERAL DE REPORTES")
    print("=" * 80)

    # ========== PUNTO 1: PRODUCTOS ACTIVOS EN CATÁLOGO ==========
    print("\n1️⃣  PRODUCTOS ACTIVOS EN CATÁLOGO")
    print("-" * 80)

    total_productos = Producto.query.count()
    valor_inventario = 0

    for p in Producto.query.all():
        stock_value = (p.stock_actual or 0) * (
            p.costo_unitario or p.precio_unitario or 0
        )
        valor_inventario += stock_value

    print(f"   Cantidad: {total_productos}")
    print(f"   Valor: ${valor_inventario:,.2f}")

    # Mostrar algunos ejemplos
    print(f"\n   Primeros 3 productos:")
    for p in Producto.query.limit(3).all():
        print(
            f"     - {p.nombre}: Stock={p.stock_actual}, Precio=${p.costo_unitario or p.precio_unitario}"
        )

    # ========== PUNTO 2: VALOR TOTAL DEL INVENTARIO ==========
    print("\n2️⃣  VALOR TOTAL DEL INVENTARIO")
    print("-" * 80)
    print(f"   Total Productos: {total_productos}")
    print(f"   Valor Inventario: ${valor_inventario:,.2f}")
    print("   ✓ Debería ser IGUAL al punto 1")

    # ========== PUNTO 3: PRODUCTOS CON STOCK BAJO ==========
    print("\n3️⃣  PRODUCTOS CON STOCK BAJO")
    print("-" * 80)

    stock_bajo_items = Producto.query.filter(
        Producto.stock_actual < Producto.stock_minimo
    ).all()

    stock_bajo_count = len(stock_bajo_items)
    valor_stock_bajo = sum(
        (p.stock_actual or 0) * (p.costo_unitario or p.precio_unitario or 0)
        for p in stock_bajo_items
    )

    print(f"   Cantidad: {stock_bajo_count}")
    print(f"   Valor: ${valor_stock_bajo:,.2f}")

    if stock_bajo_items:
        print(f"\n   Productos con stock bajo:")
        for p in stock_bajo_items[:5]:
            print(
                f"     - {p.nombre}: Stock Actual={p.stock_actual}, Stock Mínimo={p.stock_minimo}"
            )
    else:
        print("   ✓ No hay productos con stock bajo")

    # ========== PUNTO 4: ÓRDENES DE COMPRA ==========
    print("\n4️⃣  ÓRDENES DE COMPRA")
    print("-" * 80)

    ordenes = Orden.query.all()
    total_ordenes = len(ordenes)
    total_ordenes_con_iva = sum(float(o.total or 0) * 1.16 for o in ordenes)

    print(f"   Cantidad: {total_ordenes}")
    print(f"   Valor (sin IVA): ${sum(float(o.total or 0) for o in ordenes):,.2f}")
    print(f"   Valor (con IVA): ${total_ordenes_con_iva:,.2f}")

    if ordenes:
        print(f"\n   Primeras 3 órdenes:")
        for o in ordenes[:3]:
            print(f"     - OC-{o.numero}: ${o.total} (Estado: {o.estado})")

    # ========== PUNTO 5: FACTURAS REGISTRADAS ==========
    print("\n5️⃣  FACTURAS REGISTRADAS")
    print("-" * 80)

    facturas = Factura.query.all()
    total_facturas = len(facturas)

    total_facturas_valor = 0
    for f in facturas:
        if hasattr(f, "total_con_iva") and f.total_con_iva:
            total_facturas_valor += float(f.total_con_iva)
        else:
            # Calcular con IVA si no existe campo
            total_facturas_valor += float(f.total or 0) * 1.16

    print(f"   Cantidad: {total_facturas}")
    print(f"   Valor (con IVA): ${total_facturas_valor:,.2f}")

    if facturas:
        print(f"\n   Primeras 3 facturas:")
        for f in facturas[:3]:
            valor = (
                float(f.total_con_iva)
                if hasattr(f, "total_con_iva") and f.total_con_iva
                else float(f.total or 0) * 1.16
            )
            print(f"     - Factura {f.numero}: ${valor:,.2f}")

    # ========== PUNTO 6: TOTAL REQUISICIONES ==========
    print("\n6️⃣  TOTAL REQUISICIONES")
    print("-" * 80)

    requisiciones = Requisicion.query.all()
    total_requisiciones = len(requisiciones)
    valor_total_requisiciones = sum(float(r.total or 0) for r in requisiciones)

    print(f"   Cantidad: {total_requisiciones}")
    print(f"   Valor Total: ${valor_total_requisiciones:,.2f}")

    # Análisis de estados
    print(f"\n   Requisiciones por estado:")
    for req in requisiciones:
        print(f"     - {req.numero}: Estado={req.estado}, Valor=${req.total}")

    # ========== PUNTO 7: REQUISICIONES ENTREGADAS ==========
    print("\n7️⃣  REQUISICIONES ENTREGADAS")
    print("-" * 80)

    # El código original busca 'Entregada', pero el estado final es 'Recibida'
    # Vamos a chequear ambos

    entregadas_estado_entregada = [r for r in requisiciones if r.estado == "Entregada"]
    entregadas_estado_recibida = [r for r in requisiciones if r.estado == "Recibida"]

    print(
        f"   Requisiciones con estado='Entregada': {len(entregadas_estado_entregada)}"
    )
    print(f"   Requisiciones con estado='Recibida': {len(entregadas_estado_recibida)}")

    valor_entregadas = sum(float(r.total or 0) for r in entregadas_estado_entregada)
    valor_recibidas = sum(float(r.total or 0) for r in entregadas_estado_recibida)

    print(f"\n   Valor (Entregada): ${valor_entregadas:,.2f}")
    print(f"   Valor (Recibida): ${valor_recibidas:,.2f}")

    print(f"\n   ⚠️  PROBLEMA DETECTADO:")
    print(
        f"       - El código busca estado='Entregada' pero el estado final real es='Recibida'"
    )
    print(
        f"       - Encontradas: {len(entregadas_estado_entregada)} (debería ser {len(entregadas_estado_recibida)})"
    )

    if entregadas_estado_entregada:
        print(
            f"\n   Requisiciones en estado 'Entregada' (debería estar en 'Recibida'):"
        )
        for r in entregadas_estado_entregada:
            print(f"     - {r.numero}: ${r.total}")

    # ========== PUNTO 8: REQUISICIONES PENDIENTES ==========
    print("\n8️⃣  REQUISICIONES PENDIENTES")
    print("-" * 80)

    # El código original busca 'Pendiente' || 'Aprobada'
    pendientes_original = [
        r for r in requisiciones if r.estado in ["Pendiente", "Aprobada"]
    ]

    print(
        f"   Requisiciones con estado='Pendiente' o 'Aprobada': {len(pendientes_original)}"
    )

    valor_pendientes = sum(float(r.total or 0) for r in pendientes_original)
    print(f"   Valor: ${valor_pendientes:,.2f}")

    print(f"\n   Estados pendientes encontrados:")
    estados_pendientes = {}
    for r in requisiciones:
        if r.estado not in ["Entregada", "Recibida", "Rechazada"]:
            estados_pendientes[r.estado] = estados_pendientes.get(r.estado, 0) + 1

    for estado, count in estados_pendientes.items():
        print(f"     - {estado}: {count}")

    # ========== RESUMEN DE PROBLEMAS ==========
    print("\n" + "=" * 80)
    print("RESUMEN DE PROBLEMAS ENCONTRADOS")
    print("=" * 80)

    problemas = []

    if len(entregadas_estado_entregada) == 0 and len(entregadas_estado_recibida) > 0:
        problemas.append(
            {
                "punto": 7,
                "nombre": "Requisiciones Entregadas",
                "problema": "Busca estado='Entregada' pero el estado final es 'Recibida'",
                "encontrado": len(entregadas_estado_entregada),
                "esperado": len(entregadas_estado_recibida),
                "valor_encontrado": valor_entregadas,
                "valor_esperado": valor_recibidas,
            }
        )

    if not problemas:
        print("✓ No se detectaron problemas - TODO CORRECTO")
    else:
        for i, p in enumerate(problemas, 1):
            print(f"\n{i}. PUNTO {p['punto']}: {p['nombre']}")
            print(f"   Problema: {p['problema']}")
            print(
                f"   Encontrado: {p['encontrado']} (Valor: ${p['valor_encontrado']:,.2f})"
            )
            print(f"   Esperado: {p['esperado']} (Valor: ${p['valor_esperado']:,.2f})")

    print("\n" + "=" * 80)


if __name__ == "__main__":
    from app import app

    with app.app_context():
        analizar_resumen()
