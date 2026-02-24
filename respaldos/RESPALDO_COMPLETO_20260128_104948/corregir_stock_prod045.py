#!/usr/bin/env python
"""
Script para corregir el stock del producto PROD-045 (Jalador para vidrios)
"""

from app import db, create_app
from src.models.inventario import Producto

app = create_app()

with app.app_context():
    # Buscar el producto PROD-045
    producto = Producto.query.filter_by(sku="PROD-045").first()

    if producto:
        print(f"\n[*] Producto encontrado: {producto.nombre}")
        print(f"[*] Stock anterior: {producto.stock_actual}")

        # Actualizar el stock a 4
        producto.stock_actual = 4
        db.session.commit()

        print(f"[SUCCESS] Stock actualizado a: {producto.stock_actual}")
        print(f"\n✓ Corrección completada")
    else:
        print("[ERROR] Producto PROD-045 no encontrado")
