#!/usr/bin/env python
# coding: utf-8

import logging

logging.getLogger("sqlalchemy").setLevel(logging.CRITICAL)

from app import app, db
from src.models.inventario import Lote, Producto
from src.models.compras import OrdenCompra
from src.models.requisiciones import Requisicion, RequisicionDetalle

app.app_context().push()

# REPORTE 1
print("=== REPORTE 1: INVENTARIO INICIAL ===\n")
oc = OrdenCompra.query.filter(OrdenCompra.numero.like("%Inicial%")).first()
if oc:
    print(f"OC Encontrada: {oc.numero} ({oc.fecha_creacion})")
    lotes = Lote.query.filter_by(orden_compra_id=oc.id).all()
    print(f"Lotes: {len(lotes)}")
    total_cant = sum(float(l.cantidad_inicial) for l in lotes)
    print(f"Total Cantidad Inicial: {total_cant:.2f}")
else:
    print("No se encontro OC-INICIAL")

# REPORTE 2
print("\n=== REPORTE 2: OC/FACTURA ACTUAL ===\n")
todos_lotes = Lote.query.all()
print(f"Total Lotes en BD: {len(todos_lotes)}")
total_ingresado = sum(float(l.cantidad_inicial) for l in todos_lotes)
total_disponible = sum(float(l.cantidad_disponible) for l in todos_lotes)
print(f"Total Ingresado: {total_ingresado:.2f}")
print(f"Total Disponible: {total_disponible:.2f}")
print(f"Total Consumido: {total_ingresado - total_disponible:.2f}")

# REPORTE 3
print("\n=== REPORTE 3: REQUISICIONES ENTREGADAS ===\n")
req_entregadas = Requisicion.query.filter(
    Requisicion.estado.in_(["Entregada", "ENTREGADA", "Completada", "COMPLETADA"])
).all()
print(f"Requisiciones Entregadas: {len(req_entregadas)}")

total_entregado = 0
for req in req_entregadas:
    for det in req.detalles:
        total_entregado += float(det.cantidad_solicitada)

print(f"Total Entregado: {total_entregado:.2f}")

# VALIDACION
print("\n=== VALIDACION ===\n")
balance = total_ingresado - total_entregado - total_disponible
print(f"Ingresado: {total_ingresado:.2f}")
print(f"Entregado: {total_entregado:.2f}")
print(f"Disponible: {total_disponible:.2f}")
print(f"Balance: {balance:.2f}")

if abs(balance) < 0.01:
    print("OK: Flujo consistente")
else:
    print(f"ALERTA: Discrepancia de {balance:.2f}")
