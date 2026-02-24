#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para limpiar y resetear PROD-075, PROD-076, PROD-077
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from src.models.inventario import Producto
from src.models.requisiciones import RequisicionDetalle
from src.models.compras import OrdenCompraDetalle
from src.models.inventario import MovimientoInventario

app = create_app()


def limpiar_productos():
    """Limpia completamente los productos 075, 076, 077"""

    with app.app_context():
        print("\n" + "=" * 100)
        print("LIMPIEZA DE PROD-075, PROD-076, PROD-077")
        print("=" * 100)

        skus = ["PROD-075", "PROD-076", "PROD-077"]

        for sku in skus:
            prod = Producto.query.filter_by(sku=sku).first()

            if not prod:
                print(f"\n❌ {sku} NO ENCONTRADO")
                continue

            print(f"\n{sku} - {prod.nombre}")
            # Eliminar órdenes de compra asociadas
            oc_detalles = OrdenCompraDetalle.query.filter_by(producto_id=prod.id).all()
            print(f"Eliminando {len(oc_detalles)} detalles de órdenes de compra")
            for detalle in oc_detalles:
                db.session.delete(detalle)

            # Eliminar movimientos de inventario
            movimientos = MovimientoInventario.query.filter_by(
                producto_id=prod.id
            ).all()
            print(f"Eliminando {len(movimientos)} movimientos de inventario")
            for mov in movimientos:
                db.session.delete(mov)

            # Resetear stock a 0
            prod.stock_actual = 0
            print(f"Stock reseteado a 0")

        # Commit de todos los cambios
        try:
            db.session.commit()
            print("\n✅ LIMPIEZA COMPLETADA CON ÉXITO")
        except Exception as e:
            db.session.rollback()
            print(f"\n❌ ERROR: {e}")


if __name__ == "__main__":
    limpiar_productos()
