#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para analizar el flujo de inventario de PROD-002 sin salida de Flask
"""
import sys
import os
from datetime import datetime

# Configurar rutas
sys.path.insert(0, os.path.dirname(__file__))
os.environ["FLASK_ENV"] = "development"

# Importar logging
import logging

logging.basicConfig(level=logging.CRITICAL)  # Silenciar logs

from app import create_app, db
from src.models import (
    Producto,
    OrdenCompra,
    OrdenCompraDetalle,
    Requisicion,
    RequisicionDetalle,
)

# Crear app sin salida
app = create_app()
app.app_context().push()

# Producto a analizar
SKU = "PROD-002"

# Buscar producto
producto = Producto.query.filter_by(sku=SKU).first()

if not producto:
    print(f"❌ Producto {SKU} no encontrado")
    sys.exit(1)

print("\n" + "=" * 120)
print("ANÁLISIS DETALLADO DE FLUJO DE INVENTARIO - PRODUCTO PROD-002")
print("=" * 120)
print(f"\nProducto: {producto.nombre}")
print(f"SKU: {producto.sku}")
print(f"Stock Actual en Base de Datos: {producto.stock_actual} unidades\n")

# ============================================================================
# 1. ÓRDENES DE COMPRA (OC)
# ============================================================================
print("=" * 120)
print("1. ÓRDENES DE COMPRA (OC)")
print("=" * 120)

ocs = (
    db.session.query(OrdenCompra, OrdenCompraDetalle)
    .join(OrdenCompraDetalle, OrdenCompra.id == OrdenCompraDetalle.orden_compra_id)
    .filter(OrdenCompraDetalle.producto_id == producto.id)
    .order_by(OrdenCompra.fecha_creacion)
    .all()
)

print(f"\nTotal de órdenes de compra encontradas: {len(ocs)}\n")

if len(ocs) > 0:
    print(
        f"{'OC':<15} {'Proveedor':<35} {'Fecha':<12} {'Cantidad':<10} {'Costo Unit':<12} {'Monto':<15} {'Estado':<15}"
    )
    print("-" * 120)

    total_oc = 0
    oc_inicial = None
    oc_inicial_cantidad = 0

    for oc, detalle in ocs:
        cant = float(detalle.cantidad) if detalle.cantidad else 0
        costo = float(detalle.costo_unitario) if detalle.costo_unitario else 0
        monto = cant * costo
        total_oc += cant

        fecha_str = (
            oc.fecha_creacion.strftime("%d/%m/%Y") if oc.fecha_creacion else "N/A"
        )

        # Identificar OC-INICIAL (primera OC o de fecha 01/01)
        if oc_inicial is None:
            oc_inicial = oc
            oc_inicial_cantidad = cant
            print(
                f"{oc.numero:<15} {(oc.proveedor.nombre if oc.proveedor else 'N/A'):<35} {fecha_str:<12} {cant:<10.2f} ${costo:<11.6f} ${monto:<14.2f} {oc.estado:<15} [OC-INICIAL]"
            )
        else:
            print(
                f"{oc.numero:<15} {(oc.proveedor.nombre if oc.proveedor else 'N/A'):<35} {fecha_str:<12} {cant:<10.2f} ${costo:<11.6f} ${monto:<14.2f} {oc.estado:<15}"
            )

    print()
    print(f"TOTAL RECIBIDO POR OC: {total_oc} unidades")
    print(
        f"  - OC-INICIAL: {oc_inicial_cantidad} unidades ({oc_inicial.numero} del {oc_inicial.fecha_creacion.strftime('%d/%m/%Y')})"
    )
    print(f"  - Órdenes posteriores: {total_oc - oc_inicial_cantidad} unidades")

# ============================================================================
# 2. REQUISICIONES ENTREGADAS
# ============================================================================
print("\n" + "=" * 120)
print("2. REQUISICIONES ENTREGADAS")
print("=" * 120)

reqs = (
    db.session.query(Requisicion, RequisicionDetalle)
    .join(RequisicionDetalle, Requisicion.id == RequisicionDetalle.requisicion_id)
    .filter(
        RequisicionDetalle.producto_id == producto.id, Requisicion.estado == "Entregada"
    )
    .order_by(Requisicion.fecha_entrega)
    .all()
)

print(f"\nTotal de requisiciones entregadas: {len(reqs)}\n")

if len(reqs) > 0:
    print(
        f"{'Requisición':<20} {'Fecha Entrega':<15} {'Solicitado':<12} {'Entregado':<12} {'Área':<20} {'Solicitante':<20}"
    )
    print("-" * 120)

    total_entregado = 0

    for req, detalle in reqs:
        solicitado = (
            float(detalle.cantidad_solicitada) if detalle.cantidad_solicitada else 0
        )
        entregado = (
            float(detalle.cantidad_entregada) if detalle.cantidad_entregada else 0
        )
        total_entregado += entregado

        fecha_str = (
            req.fecha_entrega.strftime("%d/%m/%Y") if req.fecha_entrega else "N/A"
        )
        area = req.area.nombre if req.area else "N/A"
        solicitante = req.solicitante.nombre if req.solicitante else "N/A"

        print(
            f"{req.numero:<20} {fecha_str:<15} {solicitado:<12.2f} {entregado:<12.2f} {area:<20} {solicitante:<20}"
        )

    print()
    print(f"TOTAL ENTREGADO POR REQUISICIÓN: {total_entregado} unidades")
else:
    total_entregado = 0
    print("No hay requisiciones entregadas para este producto")

# ============================================================================
# 3. CÁLCULO CON FÓRMULA
# ============================================================================
print("\n" + "=" * 120)
print("3. CÁLCULO CON FÓRMULA")
print("=" * 120)

print(
    f"\nFórmula: OC-INICIAL + OC Posteriores - Requisiciones Entregadas = Stock Teórico\n"
)

oc_posteriores = total_oc - oc_inicial_cantidad

stock_teorico = oc_inicial_cantidad + oc_posteriores - total_entregado

print(f"OC-INICIAL:                    {oc_inicial_cantidad:>10.2f} unidades")
print(f"+ Órdenes Posteriores:         {oc_posteriores:>10.2f} unidades")
print(f"- Requisiciones Entregadas:    {total_entregado:>10.2f} unidades")
print(f"{'='*50}")
print(f"STOCK TEÓRICO CALCULADO:       {stock_teorico:>10.2f} unidades")
print()
print(f"STOCK ACTUAL EN BASE DE DATOS:  {producto.stock_actual:>10.2f} unidades")
print()

# Comparación
diferencia = float(producto.stock_actual) - stock_teorico

if abs(diferencia) < 0.01:
    print(f"✅ RESULTADO: Los valores COINCIDEN PERFECTAMENTE")
    print(f"   Diferencia: {diferencia:.2f} unidades")
else:
    print(f"❌ RESULTADO: HAY UNA DISCREPANCIA")
    print(f"   Diferencia: {diferencia:.2f} unidades")
    print(
        f"   Stock actual es {'MAYOR' if diferencia > 0 else 'MENOR'} que lo esperado"
    )

# ============================================================================
# 4. DETALLES DE REQUISICIONES
# ============================================================================
print("\n" + "=" * 120)
print("4. DETALLES DE CADA REQUISICIÓN ANALIZADA")
print("=" * 120)

if len(reqs) == 0:
    print("\nNo hay requisiciones para analizar")
else:
    for idx, (req, detalle) in enumerate(reqs, 1):
        print(f"\n[Requisición {idx}]")
        print(f"  Número:              {req.numero}")
        print(
            f"  Fecha Entrega:       {req.fecha_entrega.strftime('%d/%m/%Y %H:%M:%S') if req.fecha_entrega else 'N/A'}"
        )
        print(f"  Estado:              {req.estado}")
        print(f"  Área Solicitante:    {req.area.nombre if req.area else 'N/A'}")
        print(
            f"  Solicitante:         {req.solicitante.nombre if req.solicitante else 'N/A'}"
        )
        print(
            f"  Cantidad Solicitada: {detalle.cantidad_solicitada if detalle.cantidad_solicitada else 0}"
        )
        print(
            f"  Cantidad Entregada:  {detalle.cantidad_entregada if detalle.cantidad_entregada else 0}"
        )

print("\n" + "=" * 120)
print("FIN DEL ANÁLISIS")
print("=" * 120 + "\n")
