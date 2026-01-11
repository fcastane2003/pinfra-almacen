#!/usr/bin/env python
# -*- coding: utf-8 -*-

from app import create_app
from src.models.compras import Factura, FacturaDetalle
from src.models.inventario import Producto, MovimientoInventario

app = create_app()
with app.app_context():
    fac = Factura.query.filter_by(numero_factura="FAC-INICIAL").first()

    if fac:
        print(f"FAC-INICIAL found: ID={fac.id}")
        print(f"Total detalles: {len(fac.detalles)}")
        print(f"Estado: {fac.estado}")
        print(f"Procesada inventario: {fac.procesada_inventario}")
        print(f"\nFirst 10 detalles:")
        for d in fac.detalles[:10]:
            prod = Producto.query.get(d.producto_id)
            print(f'  {prod.codigo if prod else "UNKNOWN"}: cantidad={d.cantidad}')

        # Also check current stock totals
        print(f"\n\nCurrent Stock Summary:")
        total_stock = sum(float(p.stock_actual or 0) for p in Producto.query.all())
        total_detalles = sum(float(d.cantidad or 0) for d in fac.detalles)

        print(f"Total detalles cantidad: {total_detalles}")
        print(f"Total current stock_actual: {total_stock}")
        print(
            f"Ratio (stock/detalles): {total_stock/total_detalles if total_detalles > 0 else 0:.2f}"
        )
    else:
        print("FAC-INICIAL not found!")
