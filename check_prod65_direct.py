#!/usr/bin/env python3
"""
VERIFICACIÓN DIRECTA PROD-65
Revisar específicamente qué lotes tiene PROD-65 en la BD
"""

from app import app, db
from src.models.inventario import Producto
from src.models.trazabilidad_fifo import TrazabilidadLotesFifo
from src.models.compras import OrdenCompra

with app.app_context():
    print("\n" + "=" * 80)
    print("VERIFICACIÓN ESPECÍFICA DE PROD-65")
    print("=" * 80)

    # Producto 65
    prod_65 = Producto.query.get(65)
    if prod_65:
        print("\n[DATOS PRODUCTO]")
        print(f"ID: {prod_65.id}")
        print(f"SKU: {prod_65.sku}")
        print(f"NOMBRE: {prod_65.nombre}")
        print(f"STOCK ACTUAL: {prod_65.stock_actual}")

    # Lotes de PROD-65
    lotes_65 = TrazabilidadLotesFifo.query.filter_by(producto_id=65).all()
    print(f"\n[LOTES DE PROD-65] Total: {len(lotes_65)}")

    for i, lote in enumerate(lotes_65, 1):
        oc = OrdenCompra.query.get(lote.orden_compra_id)
        oc_num = oc.numero if oc else "???"
        print(
            f"{i}. {lote.numero_lote:20} | OC: {oc_num:15} | Inicial: {lote.cantidad_inicial:8} | Disponible: {lote.cantidad_disponible:8}"
        )

    # Suma
    total_lotes = sum(float(lote.cantidad_disponible) for lote in lotes_65)
    print(f"\nTOTAL LOTES (disponible): {total_lotes}")
    print(f"STOCK ACTUAL EN TABLA: {prod_65.stock_actual}")
    print(
        f"COINCIDEN: {'SI' if float(prod_65.stock_actual) == total_lotes else 'NO - ERROR!'}"
    )

    print("\n" + "=" * 80)
