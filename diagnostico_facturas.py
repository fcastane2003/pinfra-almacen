#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Diagnosticar el estado de facturas y orden de compra inicial"""

from app import create_app
from src.models.compras import Factura, FacturaDetalle, OrdenCompra
from src.models.inventario import Producto, MovimientoInventario

app = create_app()

with app.app_context():
    print("\n" + "=" * 100)
    print("DIAGNOSTICO DE FACTURAS Y ESTADO DE INTEGRIDAD")
    print("=" * 100)

    # Verificar facturas
    print("\n[FACTURAS EN BASE DE DATOS]")
    facturas = Factura.query.all()
    print(f"Total de facturas: {len(facturas)}\n")

    for fac in facturas[:15]:
        print(
            f"Factura: {fac.numero_factura if hasattr(fac, 'numero_factura') else 'N/A'}"
        )
        print(f"  Estado: {fac.estado}")
        print(f"  Procesada Inventario: {fac.procesada_inventario}")
        print(f"  Detalles: {len(fac.detalles) if hasattr(fac, 'detalles') else 0}")

        # Mostrar detalles
        if hasattr(fac, "detalles"):
            for det in fac.detalles[:3]:
                estado_det = det.estado if hasattr(det, "estado") else "N/A"
                cantidad = (
                    det.cantidad
                    if hasattr(det, "cantidad")
                    else (
                        det.cantidad_solicitada
                        if hasattr(det, "cantidad_solicitada")
                        else "N/A"
                    )
                )
                print(
                    f"    - Detalle: Producto {det.producto_id}, Cantidad: {cantidad}, Estado: {estado_det}"
                )
        print()

    # Verificar órdenes de compra
    print("\n[ORDENES DE COMPRA EN BASE DE DATOS]")
    ordenes = OrdenCompra.query.all()
    print(f"Total de órdenes de compra: {len(ordenes)}\n")

    for oc in ordenes[:10]:
        print(f"OC: {oc.numero if hasattr(oc, 'numero') else 'N/A'}")
        print(f"  Estado: {oc.estado if hasattr(oc, 'estado') else 'N/A'}")
        print(f"  Detalles: {len(oc.detalles) if hasattr(oc, 'detalles') else 0}")
        print()

    # Verificar movimientos de inventario
    print("\n[MOVIMIENTOS DE INVENTARIO]")
    movimientos = MovimientoInventario.query.all()
    print(f"Total de movimientos: {len(movimientos)}")

    # Agrupar por tipo
    entradas = MovimientoInventario.query.filter_by(tipo="Entrada").all()
    salidas = MovimientoInventario.query.filter_by(tipo="Salida").all()
    print(f"  - Entradas: {len(entradas)}")
    print(f"  - Salidas: {len(salidas)}")

    # Ver primeros movimientos
    print("\nPrimeros 10 movimientos:\n")
    for mov in movimientos[:10]:
        print(f"Movimiento ID {mov.id}")
        print(f"  Tipo: {mov.tipo}")
        print(f"  Producto: {mov.producto_id}")
        print(f"  Cantidad: {mov.cantidad}")
        print(f"  Referencia: {mov.referencia_tipo} - {mov.referencia_id}")
        print()

    # Verificar si OC-INICIAL existe
    print("\n[BUSCANDO OC-INICIAL]")
    oc_inicial = Factura.query.filter(Factura.numero_factura.ilike("%INICIAL%")).all()
    print(f"Facturas con 'INICIAL' en el número: {len(oc_inicial)}")
    for fac in oc_inicial:
        print(
            f"  - {fac.numero_factura}: Estado={fac.estado}, Detalles={len(fac.detalles)}"
        )
