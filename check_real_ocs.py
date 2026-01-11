#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Verificar órdenes reales de compra con facturas"""
from app import db, app
from src.models.compras import OrdenCompra, Factura
from src.models.inventario import Producto

with app.app_context():
    print("\n" + "=" * 80)
    print("ÓRDENES DE COMPRA CON FACTURAS REALES EN LA BD")
    print("=" * 80)

    # Obtener OCs que tienen factura asociada
    ocs_con_fact = (
        db.session.query(OrdenCompra)
        .filter(
            OrdenCompra.id.in_(db.session.query(Factura.orden_compra_id).distinct())
        )
        .limit(10)
        .all()
    )

    print(f"\nTotal de OCs con Factura: {len(ocs_con_fact)}\n")

    if ocs_con_fact:
        for i, oc in enumerate(ocs_con_fact, 1):
            factura = Factura.query.filter_by(orden_compra_id=oc.id).first()
            print(f"{i}. Orden de Compra: {oc.numero}")
            print(f"   Factura: {factura.numero_factura if factura else 'SIN FACTURA'}")
            print(f"   Proveedor: {oc.proveedor.nombre if oc.proveedor else 'N/A'}")
            print(f"   Fecha OC: {oc.fecha_creacion}")
            print(f"   Total: ${oc.total}")
            print(f"   Estado: {oc.estado}")
            print()
    else:
        print("No hay órdenes de compra con facturas")

    print("\n" + "=" * 80)
    print("TODOS LOS PRODUCTOS EN BD")
    print("=" * 80)
    productos = Producto.query.limit(5).all()
    for p in productos:
        print(f"  ID: {p.id}, Nombre: {p.nombre}, Stock: {p.stock_actual}")
