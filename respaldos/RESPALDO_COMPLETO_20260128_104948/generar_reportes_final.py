#!/usr/bin/env python
# coding: utf-8

import logging
import sys

logging.getLogger("sqlalchemy").setLevel(logging.CRITICAL)
logging.basicConfig(level=logging.CRITICAL)

from app import app, db
from src.models.inventario import Lote, Producto
from src.models.compras import OrdenCompra
from src.models.requisiciones import Requisicion, RequisicionDetalle

app.app_context().push()

output = []

output.append("=== REPORTE 1: INVENTARIO INICIAL ===\n")
try:
    oc = OrdenCompra.query.filter(OrdenCompra.numero.like("%Inicial%")).first()
    if oc:
        output.append(f"OC Encontrada: {oc.numero} ({oc.fecha_creacion})")
        lotes = Lote.query.filter_by(orden_compra_id=oc.id).all()
        output.append(f"Lotes: {len(lotes)}")
        total_cant = sum(float(l.cantidad_inicial) for l in lotes)
        output.append(f"Total Cantidad Inicial: {total_cant:.2f}\n")
    else:
        output.append("No se encontro OC-INICIAL\n")
except Exception as e:
    output.append(f"Error en Reporte 1: {str(e)}\n")

output.append("=== REPORTE 2: OC/FACTURA ACTUAL ===\n")
try:
    todos_lotes = Lote.query.all()
    output.append(f"Total Lotes en BD: {len(todos_lotes)}")
    total_ingresado = sum(float(l.cantidad_inicial) for l in todos_lotes)
    total_disponible = sum(float(l.cantidad_disponible) for l in todos_lotes)
    output.append(f"Total Ingresado: {total_ingresado:.2f}")
    output.append(f"Total Disponible: {total_disponible:.2f}")
    output.append(f"Total Consumido: {total_ingresado - total_disponible:.2f}\n")
except Exception as e:
    output.append(f"Error en Reporte 2: {str(e)}\n")

output.append("=== REPORTE 3: REQUISICIONES ENTREGADAS ===\n")
try:
    req_entregadas = Requisicion.query.filter(
        Requisicion.estado.in_(["Entregada", "ENTREGADA", "Completada", "COMPLETADA"])
    ).all()
    output.append(f"Requisiciones Entregadas: {len(req_entregadas)}")

    total_entregado = 0
    for req in req_entregadas:
        for det in req.detalles:
            total_entregado += float(det.cantidad_solicitada)

    output.append(f"Total Entregado: {total_entregado:.2f}\n")
except Exception as e:
    output.append(f"Error en Reporte 3: {str(e)}\n")

output.append("=== VALIDACION ===\n")
try:
    output.append(f"Ingresado: {total_ingresado:.2f}")
    output.append(f"Entregado: {total_entregado:.2f}")
    output.append(f"Disponible: {total_disponible:.2f}")
    balance = total_ingresado - total_entregado - total_disponible
    output.append(f"Balance: {balance:.2f}\n")

    if abs(balance) < 0.01:
        output.append("OK: Flujo consistente")
    else:
        output.append(f"ALERTA: Discrepancia de {balance:.2f}")
except Exception as e:
    output.append(f"Error en validacion: {str(e)}")

# Escribir a archivo
with open("REPORTES_FLUJO_INVENTARIO.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(output))

# También imprimir
for line in output:
    print(line)

print("\n[OK] Reportes generados en REPORTES_FLUJO_INVENTARIO.txt")
