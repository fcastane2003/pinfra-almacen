#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Análisis EXHAUSTIVO del flujo de PROD-002
Busca TODAS las órdenes, requisiciones y movimientos
"""
import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.dirname(__file__))
os.environ["FLASK_ENV"] = "development"

import logging

logging.basicConfig(level=logging.CRITICAL)

from app import create_app, db
from src.models import (
    Producto,
    OrdenCompra,
    OrdenCompraDetalle,
    Requisicion,
    RequisicionDetalle,
    MovimientoInventario,
)

app = create_app()
app.app_context().push()

SKU = "PROD-002"
producto = Producto.query.filter_by(sku=SKU).first()

if not producto:
    print(f"Producto {SKU} no encontrado")
    sys.exit(1)

print("\n" + "=" * 140)
print(f"ANÁLISIS EXHAUSTIVO DEL FLUJO DE INVENTARIO - {SKU}")
print("=" * 140)
print(f"Producto: {producto.nombre}")
print(f"Stock Actual en BD: {producto.stock_actual} unidades\n")

# ============================================================================
# 1. TODAS LAS ÓRDENES DE COMPRA (SIN FILTROS)
# ============================================================================
print("=" * 140)
print("1. TODAS LAS ÓRDENES DE COMPRA (Sin filtros)")
print("=" * 140)

todas_ocs = (
    db.session.query(OrdenCompra, OrdenCompraDetalle)
    .join(OrdenCompraDetalle, OrdenCompra.id == OrdenCompraDetalle.orden_compra_id)
    .filter(OrdenCompraDetalle.producto_id == producto.id)
    .order_by(OrdenCompra.fecha_creacion)
    .all()
)

print(f"\nTotal OC encontradas: {len(todas_ocs)}\n")

if len(todas_ocs) > 0:
    print(
        f"{'#':<3} {'OC':<20} {'Proveedor':<35} {'Fecha':<12} {'Cantidad':<10} {'Estado':<15}"
    )
    print("-" * 140)

    total_oc_cantidad = 0
    oc_data = []

    for idx, (oc, detalle) in enumerate(todas_ocs, 1):
        cant = float(detalle.cantidad) if detalle.cantidad else 0
        total_oc_cantidad += cant
        proveedor = oc.proveedor.nombre if oc.proveedor else "N/A"
        fecha = oc.fecha_creacion.strftime("%d/%m/%Y") if oc.fecha_creacion else "N/A"

        print(
            f"{idx:<3} {oc.numero:<20} {proveedor:<35} {fecha:<12} {cant:<10.2f} {oc.estado:<15}"
        )

        oc_data.append(
            {
                "numero": oc.numero,
                "proveedor": proveedor,
                "fecha": fecha,
                "cantidad": cant,
                "estado": oc.estado,
                "fecha_creacion": oc.fecha_creacion,
            }
        )

    print()
    print(f"TOTAL CANTIDAD EN TODAS LAS OC: {total_oc_cantidad} unidades")

# ============================================================================
# 2. TODAS LAS REQUISICIONES (SIN FILTROS DE ESTADO)
# ============================================================================
print("\n" + "=" * 140)
print("2. TODAS LAS REQUISICIONES (Sin filtros de estado)")
print("=" * 140)

todas_reqs = (
    db.session.query(Requisicion, RequisicionDetalle)
    .join(RequisicionDetalle, Requisicion.id == RequisicionDetalle.requisicion_id)
    .filter(RequisicionDetalle.producto_id == producto.id)
    .order_by(Requisicion.fecha_creacion)
    .all()
)

print(f"\nTotal Requisiciones encontradas: {len(todas_reqs)}\n")

if len(todas_reqs) > 0:
    print(
        f"{'#':<3} {'Requisición':<20} {'Solicitado':<12} {'Entregado':<12} {'Estado':<15} {'Fecha':<12}"
    )
    print("-" * 140)

    total_solicitado = 0
    total_entregado = 0
    req_data = []

    for idx, (req, detalle) in enumerate(todas_reqs, 1):
        solicitado = (
            float(detalle.cantidad_solicitada) if detalle.cantidad_solicitada else 0
        )
        entregado = (
            float(detalle.cantidad_entregada) if detalle.cantidad_entregada else 0
        )
        total_solicitado += solicitado
        total_entregado += entregado

        fecha = req.fecha_creacion.strftime("%d/%m/%Y") if req.fecha_creacion else "N/A"

        print(
            f"{idx:<3} {req.numero:<20} {solicitado:<12.2f} {entregado:<12.2f} {req.estado:<15} {fecha:<12}"
        )

        req_data.append(
            {
                "numero": req.numero,
                "solicitado": solicitado,
                "entregado": entregado,
                "estado": req.estado,
                "fecha": fecha,
            }
        )

    print()
    print(f"TOTAL SOLICITADO: {total_solicitado} unidades")
    print(f"TOTAL ENTREGADO: {total_entregado} unidades")
    print(
        f"DIFERENCIA (Solicitado - Entregado): {total_solicitado - total_entregado} unidades"
    )

# ============================================================================
# 3. MOVIMIENTOS DE INVENTARIO
# ============================================================================
print("\n" + "=" * 140)
print("3. MOVIMIENTOS DE INVENTARIO (Si existen)")
print("=" * 140)

movimientos = (
    db.session.query(MovimientoInventario)
    .filter(MovimientoInventario.producto_id == producto.id)
    .order_by(MovimientoInventario.fecha_creacion)
    .all()
)

if len(movimientos) > 0:
    print(f"\nTotal movimientos encontrados: {len(movimientos)}\n")
    print(
        f"{'Fecha':<15} {'Tipo':<15} {'Cantidad':<12} {'Stock Anterior':<15} {'Stock Nuevo':<15}"
    )
    print("-" * 140)

    for mov in movimientos:
        fecha = (
            mov.fecha_creacion.strftime("%d/%m/%Y %H:%M")
            if mov.fecha_creacion
            else "N/A"
        )
        tipo = mov.tipo_movimiento if mov.tipo_movimiento else "N/A"
        cantidad = float(mov.cantidad) if mov.cantidad else 0
        stock_anterior = float(mov.stock_anterior) if mov.stock_anterior else "N/A"
        stock_nuevo = float(mov.stock_nuevo) if mov.stock_nuevo else "N/A"

        print(
            f"{fecha:<15} {tipo:<15} {cantidad:<12.2f} {str(stock_anterior):<15} {str(stock_nuevo):<15}"
        )
else:
    print("\nNo hay movimientos de inventario registrados")

# ============================================================================
# 4. ANÁLISIS LÓGICO
# ============================================================================
print("\n" + "=" * 140)
print("4. ANÁLISIS LÓGICO - SECUENCIA CORRECTA")
print("=" * 140)

print(
    f"\nFórmula correcta: SUMATORIA(OC) - SUMATORIA(Requisiciones Entregadas) = Stock Final\n"
)

print(f"SUMATORIA ÓRDENES DE COMPRA:        {total_oc_cantidad:>10.2f} unidades")
print(f"SUMATORIA REQUISICIONES ENTREGADAS: {total_entregado:>10.2f} unidades")
print(f"{'='*50}")

stock_calculado = total_oc_cantidad - total_entregado
print(f"STOCK TEÓRICO (OC - Requisiciones): {stock_calculado:>10.2f} unidades")
print()
print(
    f"STOCK ACTUAL EN BASE DE DATOS:      {float(producto.stock_actual):>10.2f} unidades"
)
print()

diferencia = float(producto.stock_actual) - stock_calculado

if abs(diferencia) < 0.01:
    print("✓ COINCIDEN PERFECTAMENTE")
else:
    print(f"✗ DISCREPANCIA: {abs(diferencia):.2f} unidades")
    print(
        f"  El stock actual es {('MAYOR' if diferencia > 0 else 'MENOR')} de lo esperado"
    )
    print(f"\n  ANÁLISIS:")
    print(
        f"  - Si llegaron 2 botellas adicionales por OC, total OC sería: {total_oc_cantidad + 2}"
    )
    print(
        f"  - Con 2 botellas adicionales: {total_oc_cantidad + 2} - {total_entregado} = {total_oc_cantidad + 2 - total_entregado}"
    )

    if (
        abs((total_oc_cantidad + 2) - total_entregado - float(producto.stock_actual))
        < 0.01
    ):
        print(f"\n  *** ENCONTRADO: Faltan 2 botellas en la OC-INICIAL ***")
        print(
            f"      OC-INICIAL debería ser: {total_oc_cantidad - float(todas_ocs[0][1].cantidad) + 2} (en lugar de {float(todas_ocs[0][1].cantidad)})"
        )

# ============================================================================
# 5. VERIFICACIÓN DE FLUJOS SIN NEGATIVOS
# ============================================================================
print("\n" + "=" * 140)
print("5. VERIFICACIÓN DE FLUJOS - VALIDACIÓN DE NEGATIVOS")
print("=" * 140)

print("\nValidando que en ningún punto el inventario quede en negativo...\n")

# Ordenar cronológicamente
eventos = []

for oc, detalle in todas_ocs:
    eventos.append(
        {
            "tipo": "OC",
            "fecha": oc.fecha_creacion,
            "numero": oc.numero,
            "cantidad": float(detalle.cantidad),
            "estado": oc.estado,
        }
    )

for req, detalle in todas_reqs:
    eventos.append(
        {
            "tipo": "REQ",
            "fecha": (
                req.fecha_entrega if req.estado == "Entregada" else req.fecha_creacion
            ),
            "numero": req.numero,
            "cantidad": (
                float(detalle.cantidad_entregada) if req.estado == "Entregada" else 0
            ),
            "estado": req.estado,
        }
    )

eventos.sort(key=lambda x: x["fecha"] if x["fecha"] else datetime.min)

stock_acumulado = 0
print(
    f"{'Fecha':<12} {'Tipo':<6} {'Número':<20} {'Cantidad':<10} {'Stock Acum.':<12} {'Estado':<15}"
)
print("-" * 140)

hay_negativos = False

for evento in eventos:
    fecha_str = evento["fecha"].strftime("%d/%m/%Y") if evento["fecha"] else "N/A"

    if evento["tipo"] == "OC":
        stock_acumulado += evento["cantidad"]
        estado_display = evento["estado"]
    else:  # REQ
        if evento["estado"] == "Entregada":
            stock_acumulado -= evento["cantidad"]
        estado_display = evento["estado"]

    print(
        f"{fecha_str:<12} {evento['tipo']:<6} {evento['numero']:<20} {evento['cantidad']:<10.2f} {stock_acumulado:<12.2f} {estado_display:<15}"
    )

    if stock_acumulado < 0:
        print(f"  *** ADVERTENCIA: STOCK NEGATIVO ***")
        hay_negativos = True

if not hay_negativos:
    print("\n✓ NO HAY PUNTOS CON STOCK NEGATIVO - FLUJO VÁLIDO")
else:
    print("\n✗ EXISTEN PUNTOS CON STOCK NEGATIVO - SE REQUIERE CORRECCIÓN")

print("\n" + "=" * 140)
print("FIN DEL ANÁLISIS")
print("=" * 140 + "\n")
