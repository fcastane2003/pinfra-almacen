#!/usr/bin/env python
"""
Script para recuperar datos de facturas y poblar ordenes_compra_detalle
"""

from app import db, create_app
from src.models.compras import OrdenCompra, OrdenCompraDetalle, Factura, FacturaDetalle
from src.models.inventario import Producto
from sqlalchemy import text

app = create_app()

with app.app_context():
    print("[*] RECUPERANDO DATOS DE FACTURAS...")

    # Contar facturas
    facturas_count = Factura.query.count()
    print(f"Total facturas: {facturas_count}")

    # Contar detalles de facturas
    facturas_detalle_count = FacturaDetalle.query.count()
    print(f"Total detalles de facturas: {facturas_detalle_count}")

    # Ver estructura de Factura
    factura = Factura.query.first()
    if factura:
        print(f"\nPrimera factura:")
        print(f"  Número: {factura.numero}")
        print(f"  Orden Compra ID: {getattr(factura, 'orden_compra_id', 'N/A')}")
        print(f"  Proveedor ID: {getattr(factura, 'proveedor_id', 'N/A')}")
        print(
            f"  Atributos: {[attr for attr in dir(factura) if not attr.startswith('_')][:15]}"
        )

    # Ver estructura de FacturaDetalle
    factura_det = FacturaDetalle.query.first()
    if factura_det:
        print(f"\nPrimer detalle de factura:")
        print(f"  Factura ID: {factura_det.factura_id}")
        print(f"  Producto ID: {factura_det.producto_id}")
        print(f"  Cantidad: {factura_det.cantidad}")
        print(f"  Precio Unitario: {getattr(factura_det, 'precio_unitario', 'N/A')}")

    # Contar ordenes sin detalles
    ordenes_sin_detalles = (
        db.session.query(OrdenCompra)
        .filter(
            ~OrdenCompra.id.in_(
                db.session.query(OrdenCompraDetalle.orden_compra_id).distinct()
            )
        )
        .count()
    )
    print(f"\nÓrdenes sin detalles: {ordenes_sin_detalles}")

    # Ver detalles de facturas
    print("\n[*] Mostrando primeras 5 facturas:")
    facturas = Factura.query.limit(5).all()
    for fac in facturas:
        print(f"\nFactura: {fac.numero}")
        print(f"  Orden Compra ID: {getattr(fac, 'orden_compra_id', None)}")
        detalles = FacturaDetalle.query.filter_by(factura_id=fac.id).all()
        print(f"  Detalles: {len(detalles)}")
        for det in detalles[:3]:
            prod = Producto.query.get(det.producto_id)
            print(
                f"    - {prod.sku if prod else 'N/A'}: {det.cantidad} x ${getattr(det, 'precio_unitario', 'N/A')}"
            )
