#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script to analyze and fix stock duplication issue
"""

from app import create_app
from src.models.compras import Factura, FacturaDetalle
from src.models.inventario import Producto, MovimientoInventario
import json

app = create_app()
with app.app_context():
    # Get FAC-INICIAL
    fac = Factura.query.filter_by(numero_factura="FAC-INICIAL").first()

    if not fac:
        print("ERROR: FAC-INICIAL not found!")
        exit(1)

    print("=" * 80)
    print("ANALISIS DE DUPLICACION DE STOCK")
    print("=" * 80)

    # Get current stock status
    total_current_stock = sum(float(p.stock_actual or 0) for p in Producto.query.all())
    total_fac_ini_cantidad = sum(float(d.cantidad or 0) for d in fac.detalles)

    print(f"\nFAC-INICIAL ID: {fac.id}")
    print(f"Total detalles: {len(fac.detalles)}")
    print(f"Total cantidad en FAC-INICIAL: {total_fac_ini_cantidad}")
    print(f"Total stock_actual en productos: {total_current_stock}")
    print(
        f"Ratio (stock/fac_inicial): {total_current_stock/total_fac_ini_cantidad if total_fac_ini_cantidad > 0 else 0:.2f}"
    )

    if total_current_stock > total_fac_ini_cantidad * 1.5:
        print("\n[ALERTA] STOCK APPEARS TO BE DUPLICATED!")

    # Count movements from FAC-INICIAL
    fac_movimientos = MovimientoInventario.query.filter(
        MovimientoInventario.referencia_tipo == "factura",
        MovimientoInventario.referencia_id == fac.id,
    ).all()

    print(f"\nMovimientos from FAC-INICIAL: {len(fac_movimientos)}")
    print(
        f"First movimento timestamp: {fac_movimientos[0].creado_en if fac_movimientos else 'N/A'}"
    )

    # Check a few products
    print("\n" + "=" * 80)
    print("SAMPLE PRODUCTS ANALYSIS:")
    print("=" * 80)

    analysis = []
    for i, d in enumerate(fac.detalles[:5]):
        prod = Producto.query.get(d.producto_id)
        if prod:
            analysis.append(
                {
                    "sku": prod.sku,
                    "fac_inicial_cantidad": float(d.cantidad or 0),
                    "current_stock": float(prod.stock_actual or 0),
                    "ratio": float(prod.stock_actual or 0) / float(d.cantidad or 1),
                }
            )
            print(f"\n{prod.sku}:")
            print(f"  FAC-INICIAL cantidad: {float(d.cantidad or 0)}")
            print(f"  Current stock_actual: {float(prod.stock_actual or 0)}")
            print(
                f"  Ratio: {float(prod.stock_actual or 0) / float(d.cantidad or 1):.2f}x"
            )

print("\n[INFO] Analysis complete. Check console output above.")
