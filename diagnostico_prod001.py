#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Diagnosticar por qué PROD-001 no tiene stock actualizado"""

from app import create_app
from src.models.inventario import Producto
from src.models.compras import Factura, FacturaDetalle

app = create_app()

with app.app_context():
    print("\n" + "=" * 120)
    print("DIAGNOSTICO: PROD-001 - Stock no actualizado")
    print("=" * 120)

    # Obtener PROD-001
    prod = Producto.query.filter_by(sku="PROD-001").first()
    if not prod:
        print("[ERROR] PROD-001 no encontrado")
        exit(1)

    print(f"\nProducto: {prod.sku} - {prod.nombre}")
    print(f"Stock Actual en BD: {prod.stock_actual}")

    # Buscar facturas completadas con este producto
    print("\n[FACTURAS COMPLETADAS CON ESTE PRODUCTO]")

    facturas = Factura.query.filter_by(estado="Completada").all()
    encontrados = []

    for fac in facturas:
        for det in fac.detalles:
            if det.producto_id == prod.id:
                encontrados.append({"factura": fac, "detalle": det})

    if not encontrados:
        print("No se encontraron facturas completadas para este producto")
    else:
        print(f"Se encontraron {len(encontrados)} detalles:\n")
        for i, item in enumerate(encontrados, 1):
            fac = item["factura"]
            det = item["detalle"]
            print(f"{i}. Factura {fac.numero_factura}")
            print(f"   Estado: {fac.estado}")
            print(f"   Procesada Inventario: {fac.procesada_inventario}")
            print(f"   Detalle Estado: {det.estado}")
            print(f"   Cantidad: {det.cantidad}")

            # Buscar movimientos de inventario para este detalle
            from src.models.inventario import MovimientoInventario

            movs = MovimientoInventario.query.filter(
                MovimientoInventario.producto_id == prod.id,
                MovimientoInventario.referencia_tipo == "factura",
                MovimientoInventario.referencia_id == fac.id,
            ).all()

            if movs:
                print(f"   Movimientos de inventario: {len(movs)}")
                for mov in movs:
                    print(f"     - Tipo: {mov.tipo}, Cantidad: {mov.cantidad}")
            else:
                print(f"   Movimientos de inventario: NINGUNO (PROBLEMA!)")
            print()
