from app import app
from src.models.inventario import Producto
from src.models.compras import OrdenCompra, OrdenCompraDetalle, Factura, FacturaDetalle
from sqlalchemy import func

with app.app_context():
    productos = Producto.query.all()

    print("\n=== DIAGNOSTICO DE OC-INICIAL VS OC/FACTURAS ===\n")

    diferencias = []

    for producto in productos:
        # OC-INICIAL: Ordenes de compra confirmadas
        oc_inicial = (
            OrdenCompraDetalle.query.join(OrdenCompra)
            .filter(
                OrdenCompraDetalle.producto_id == producto.id,
                OrdenCompra.estado.in_(["Confirmada", "Pendiente", "Entregada"]),
            )
            .with_entities(func.sum(OrdenCompraDetalle.cantidad))
            .scalar()
        ) or 0

        # OC/FACTURAS: Facturas recibidas
        total_facturas = (
            FacturaDetalle.query.join(Factura)
            .filter(
                FacturaDetalle.producto_id == producto.id, Factura.estado != "Cancelada"
            )
            .with_entities(func.sum(FacturaDetalle.cantidad))
            .scalar()
        ) or 0

        if oc_inicial != total_facturas:
            print(f"SKU: {producto.sku} - {producto.nombre}")
            print(f"  OC-INICIAL: {oc_inicial}")
            print(f"  OC/FACTURAS: {total_facturas}")
            print(f"  DIFERENCIA: {oc_inicial - total_facturas}\n")
            diferencias.append(
                {
                    "sku": producto.sku,
                    "oc_inicial": oc_inicial,
                    "facturas": total_facturas,
                    "diff": oc_inicial - total_facturas,
                }
            )

    print(f"\nTotal con diferencia: {len(diferencias)}")
