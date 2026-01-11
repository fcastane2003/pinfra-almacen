#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para revisar datos reales en la base de datos
"""
from app import app, db
from src.models.inventario import Producto
from src.models.compras import Factura, FacturaDetalle, OrdenCompra, OrdenCompraDetalle
from src.models.requisiciones import Requisicion, RequisicionDetalle

with app.app_context():
    print("=" * 60)
    print("=== INVENTARIO ACTUAL ===")
    print("=" * 60)

    productos = db.session.query(Producto).all()
    print(f"\nTotal Productos: {len(productos)}")

    facturas = db.session.query(Factura).all()
    print(f"Total Facturas: {len(facturas)}")
    estados_f = (
        db.session.query(Factura.estado, db.func.count()).group_by(Factura.estado).all()
    )
    print(f"  Facturas por estado: {estados_f}")

    ordenes = db.session.query(OrdenCompra).all()
    print(f"\nTotal Órdenes de Compra: {len(ordenes)}")
    estados_o = (
        db.session.query(OrdenCompra.estado, db.func.count())
        .group_by(OrdenCompra.estado)
        .all()
    )
    print(f"  Órdenes por estado: {estados_o}")

    requisiciones = db.session.query(Requisicion).all()
    print(f"\nTotal Requisiciones: {len(requisiciones)}")
    estados_r = (
        db.session.query(Requisicion.estado, db.func.count())
        .group_by(Requisicion.estado)
        .all()
    )
    print(f"  Requisiciones por estado: {estados_r}")

    print("\n" + "=" * 60)
    print("=== ANÁLISIS DE DATOS PARA TRAZABILIDAD FIFO ===")
    print("=" * 60)

    facturas_recibidas = db.session.query(Factura).filter_by(estado="Recibida").all()
    print(f"\nFacturas Recibidas: {len(facturas_recibidas)}")
    if facturas_recibidas:
        print(f"  Monto total: ${sum(f.total or 0 for f in facturas_recibidas):.2f}")
        print(
            f"  Ítems en facturas: {db.session.query(db.func.count(FacturaDetalle.id)).filter(FacturaDetalle.factura_id.in_([f.id for f in facturas_recibidas])).scalar()}"
        )

    requisiciones_entregadas = (
        db.session.query(Requisicion).filter_by(estado="Entregada").all()
    )
    print(f"\nRequisiciones Entregadas: {len(requisiciones_entregadas)}")
    if requisiciones_entregadas:
        print(
            f"  Monto total: ${sum(r.total or 0 for r in requisiciones_entregadas):.2f}"
        )
        print(
            f"  Ítems en requisiciones: {db.session.query(db.func.count(RequisicionDetalle.id)).filter(RequisicionDetalle.requisicion_id.in_([r.id for r in requisiciones_entregadas])).scalar()}"
        )

    ordenes_recibidas = db.session.query(OrdenCompra).filter_by(estado="Recibida").all()
    print(f"\nÓrdenes de Compra Recibidas: {len(ordenes_recibidas)}")
    if ordenes_recibidas:
        print(f"  Monto total: ${sum(o.total or 0 for o in ordenes_recibidas):.2f}")
        print(
            f"  Ítems en órdenes: {db.session.query(db.func.count(OrdenCompraDetalle.id)).filter(OrdenCompraDetalle.orden_compra_id.in_([o.id for o in ordenes_recibidas])).scalar()}"
        )

    print("\n" + "=" * 60)
    print("=== MUESTRA DE DATOS ===")
    print("=" * 60)

    if facturas_recibidas:
        print(f"\nÚltimas 3 Facturas Recibidas:")
        for f in facturas_recibidas[-3:]:
            print(
                f"  - ID {f.id}: Fecha {f.fecha}, Total: ${f.total:.2f}, Proveedor: {f.proveedor_id}"
            )

    if ordenes_recibidas:
        print(f"\nÚltimas 3 Órdenes Recibidas:")
        for o in ordenes_recibidas[-3:]:
            print(
                f"  - ID {o.id}: Fecha {o.fecha}, Total: ${o.total:.2f}, Proveedor: {o.proveedor_id}"
            )

    if requisiciones_entregadas:
        print(f"\nÚltimas 3 Requisiciones Entregadas:")
        for r in requisiciones_entregadas[-3:]:
            print(
                f"  - ID {r.id}: Fecha {r.fecha}, Total: ${r.total:.2f}, Solicitante: {r.usuario_id}"
            )

    print("\n" + "=" * 60)
