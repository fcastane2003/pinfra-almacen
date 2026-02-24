#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Análisis SIMPLE del flujo de PROD-002 - VERSIÓN SIN LOGS
"""
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))
os.environ["FLASK_ENV"] = "development"

# Silenciar TODOS los logs
import logging

logging.disable(logging.CRITICAL)

from app import create_app, db
from src.models import (
    Producto,
    OrdenCompra,
    OrdenCompraDetalle,
    Requisicion,
    RequisicionDetalle,
)

app = create_app()
app.app_context().push()

SKU = "PROD-002"
producto = Producto.query.filter_by(sku=SKU).first()

print("\n" + "=" * 100)
print(f"ANÁLISIS COMPLETO DE SECUENCIA LÓGICA - {SKU}")
print("=" * 100)
print(f"Producto: {producto.nombre}")
print(f"Stock ACTUAL en BD: {float(producto.stock_actual)} botellas\n")

# TODAS LAS OC
todas_ocs = (
    db.session.query(OrdenCompra, OrdenCompraDetalle)
    .join(OrdenCompraDetalle, OrdenCompra.id == OrdenCompraDetalle.orden_compra_id)
    .filter(OrdenCompraDetalle.producto_id == producto.id)
    .order_by(OrdenCompra.fecha_creacion)
    .all()
)

# TODAS LAS REQUISICIONES
todas_reqs = (
    db.session.query(Requisicion, RequisicionDetalle)
    .join(RequisicionDetalle, Requisicion.id == RequisicionDetalle.requisicion_id)
    .filter(RequisicionDetalle.producto_id == producto.id)
    .order_by(Requisicion.fecha_creacion)
    .all()
)

print("=" * 100)
print("1. ÓRDENES DE COMPRA REGISTRADAS")
print("=" * 100)
total_oc = 0
for idx, (oc, detalle) in enumerate(todas_ocs, 1):
    cant = float(detalle.cantidad)
    total_oc += cant
    proveedor = oc.proveedor.nombre if oc.proveedor else "N/A"
    fecha = oc.fecha_creacion.strftime("%d/%m/%Y") if oc.fecha_creacion else "N/A"
    print(
        f"  OC #{idx}: {oc.numero} | {proveedor} | {fecha} | {cant} botellas | Estado: {oc.estado}"
    )

print(f"\n  TOTAL ÓRDENES DE COMPRA: {total_oc} botellas\n")

print("=" * 100)
print("2. REQUISICIONES REGISTRADAS")
print("=" * 100)
total_solicitado = 0
total_entregado = 0
for idx, (req, detalle) in enumerate(todas_reqs, 1):
    solicitado = (
        float(detalle.cantidad_solicitada) if detalle.cantidad_solicitada else 0
    )
    entregado = float(detalle.cantidad_entregada) if detalle.cantidad_entregada else 0
    total_solicitado += solicitado
    total_entregado += entregado
    fecha = req.fecha_creacion.strftime("%d/%m/%Y") if req.fecha_creacion else "N/A"
    print(
        f"  REQ #{idx}: {req.numero} | Solicitado: {solicitado} | Entregado: {entregado} | Estado: {req.estado}"
    )

print(f"\n  TOTAL SOLICITADO: {total_solicitado} botellas")
print(f"  TOTAL ENTREGADO: {total_entregado} botellas\n")

print("=" * 100)
print("3. CÁLCULO DE SECUENCIA LÓGICA")
print("=" * 100)

stock_teorico = total_oc - total_entregado
diferencia = float(producto.stock_actual) - stock_teorico

print(f"\n  Fórmula: OC - Requisiciones Entregadas = Stock Teórico")
print(f"  {total_oc} - {total_entregado} = {stock_teorico}\n")
print(f"  Stock Teórico Calculado: {stock_teorico} botellas")
print(f"  Stock Actual en BD:      {float(producto.stock_actual)} botellas")
print(f"  Diferencia:              {diferencia} botellas\n")

if abs(diferencia) < 0.01:
    print("  RESULTADO: Correcto - Los valores coinciden")
else:
    print(f"  RESULTADO: Discrepancia de {abs(diferencia)} botellas")
    print(f"\n  SOLUCIÓN PROPUESTA:")
    print(f"  Si NO llegaron 2 botellas adicionales en otra OC:")
    print(f"  -> La OC-INICIAL debe ajustarse de 5 a 3 botellas")
    print(f"  -> Esto daría: 3 - 2 (requisiciones) = 1 botella")
    print(f"\n  Pero el stock actual es 5, lo que significa:")
    print(
        f"  -> La OC-INICIAL DEBE SER: 5 + 2 = 7 botellas (para cuadrar con -2 requisiciones)"
    )
    print(f"  -> O faltan 2 botellas en otra OC que deberían registrarse")

print("\n" + "=" * 100)
print("FIN DEL ANÁLISIS")
print("=" * 100 + "\n")
