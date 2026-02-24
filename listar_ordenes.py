#!/usr/bin/env python
from app import db, create_app
from src.models.compras import OrdenCompra, OrdenCompraDetalle

app = create_app()
with app.app_context():
    ordenes = OrdenCompra.query.order_by(OrdenCompra.fecha).all()
    print("\nOrdenes de Compra:")
    print("-" * 70)
    for orden in ordenes:
        detalles = (
            db.session.query(db.func.count())
            .filter(OrdenCompraDetalle.orden_compra_id == orden.id)
            .scalar()
        )
        print(
            f"ID: {orden.id}, Numero: {orden.numero}, Fecha: {orden.fecha}, Estado: {orden.estado}, Detalles: {detalles}"
        )

    print(f"\nTotal ordenes: {len(ordenes)}")
    print("\nDistribucion por fecha:")

    # Agrupación por tipo
    inicial = [o for o in ordenes if "INICIAL" in (o.numero or "").upper()]
    posteriores = [o for o in ordenes if "INICIAL" not in (o.numero or "").upper()]

    print(f"Órdenes con INICIAL en el número: {len(inicial)}")
    print(f"Órdenes normales (facturas): {len(posteriores)}")
