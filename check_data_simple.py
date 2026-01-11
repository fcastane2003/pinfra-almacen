#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

# Silenciar logs
import logging

logging.getLogger("sqlalchemy").setLevel(logging.CRITICAL)
logging.getLogger("app").setLevel(logging.CRITICAL)

from app import app, db
from src.models.inventario import Producto
from src.models.compras import Factura, FacturaDetalle, OrdenCompra, OrdenCompraDetalle
from src.models.requisiciones import Requisicion, RequisicionDetalle

with app.app_context():
    print("\n" + "=" * 70)
    print("INVENTARIO ACTUAL")
    print("=" * 70)

    prod_count = db.session.query(Producto).count()
    print(f"Total Productos: {prod_count}")

    facturas = db.session.query(Factura).all()
    print(f"Total Facturas: {len(facturas)}")

    ordenes = db.session.query(OrdenCompra).all()
    print(f"Total Órdenes de Compra: {len(ordenes)}")

    requisiciones = db.session.query(Requisicion).all()
    print(f"Total Requisiciones: {len(requisiciones)}")

    print("\n" + "=" * 70)
    print("DESGLOSE POR ESTADO")
    print("=" * 70)

    f_estados = (
        db.session.query(Factura.estado, db.func.count()).group_by(Factura.estado).all()
    )
    print("\nFacturas por estado:")
    for estado, count in f_estados:
        print(f"  - {estado}: {count}")

    o_estados = (
        db.session.query(OrdenCompra.estado, db.func.count())
        .group_by(OrdenCompra.estado)
        .all()
    )
    print("\nÓrdenes de Compra por estado:")
    for estado, count in o_estados:
        print(f"  - {estado}: {count}")

    r_estados = (
        db.session.query(Requisicion.estado, db.func.count())
        .group_by(Requisicion.estado)
        .all()
    )
    print("\nRequisiciones por estado:")
    for estado, count in r_estados:
        print(f"  - {estado}: {count}")

    print("\n" + "=" * 70)
    print("DATOS PARA GENERACIÓN DE TRAZABILIDAD FIFO")
    print("=" * 70)

    facturas_recibidas = db.session.query(Factura).filter_by(estado="Recibida").all()
    monto_facturas = sum(f.total or 0 for f in facturas_recibidas)
    items_facturas = db.session.query(db.func.count(FacturaDetalle.id)).scalar() or 0

    print(f"\nFacturas Recibidas: {len(facturas_recibidas)}")
    print(f"  Monto total: ${monto_facturas:,.2f}")
    print(f"  Ítems totales en facturas: {items_facturas}")

    requisiciones_entregadas = (
        db.session.query(Requisicion).filter_by(estado="Entregada").all()
    )
    monto_requisiciones = sum(r.total or 0 for r in requisiciones_entregadas)
    items_requisiciones = (
        db.session.query(db.func.count(RequisicionDetalle.id)).scalar() or 0
    )

    print(f"\nRequisiciones Entregadas: {len(requisiciones_entregadas)}")
    print(f"  Monto total: ${monto_requisiciones:,.2f}")
    print(f"  Ítems totales en requisiciones: {items_requisiciones}")

    ordenes_recibidas = db.session.query(OrdenCompra).filter_by(estado="Recibida").all()
    monto_ordenes = sum(o.total or 0 for o in ordenes_recibidas)
    items_ordenes = db.session.query(db.func.count(OrdenCompraDetalle.id)).scalar() or 0

    print(f"\nÓrdenes Recibidas: {len(ordenes_recibidas)}")
    print(f"  Monto total: ${monto_ordenes:,.2f}")
    print(f"  Ítems totales en órdenes: {items_ordenes}")

    print("\n" + "=" * 70)
