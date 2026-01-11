#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script to fix stock duplication by halving all quantities
Since all stock is exactly 2x, we'll divide by 2 for all products
"""

from app import create_app
from src.models.inventario import Producto
from decimal import Decimal

app = create_app()
with app.app_context():
    print("=" * 80)
    print("CORRIGIENDO DUPLICACION DE STOCK")
    print("=" * 80)

    # Get all products
    productos = Producto.query.all()

    print(f"\nTotal productos: {len(productos)}")

    fixed_count = 0
    total_before = 0
    total_after = 0

    for prod in productos:
        stock_before = float(prod.stock_actual or 0)

        if stock_before > 0:
            # Divide by 2
            stock_after = Decimal(str(stock_before / 2.0))
            prod.stock_actual = stock_after

            fixed_count += 1
            total_before += stock_before
            total_after += float(stock_after)

            print(f"  {prod.sku}: {stock_before} -> {float(stock_after)}")

    print(f"\nProductos ajustados: {fixed_count}")
    print(f"Stock total antes: {total_before}")
    print(f"Stock total despues: {total_after}")

    # Commit changes
    try:
        from src.models import db

        db.session.commit()
        print("\n[OK] Stock corregido exitosamente!")
    except Exception as e:
        print(f"\n[ERROR] Error al guardar cambios: {e}")
        from src.models import db

        db.session.rollback()
        exit(1)
