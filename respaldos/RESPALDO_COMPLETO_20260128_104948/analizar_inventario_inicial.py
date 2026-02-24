from app import app
from src.models.inventario import Producto, MovimientoInventario
from src.models.compras import OrdenCompra, OrdenCompraDetalle, Factura, FacturaDetalle
from sqlalchemy import func

with app.app_context():
    productos = Producto.query.all()

    print("\n=== ANALISIS DE MOVIMIENTOS DE INVENTARIO ===\n")

    for i, producto in enumerate(productos[:5]):
        print(f"\n{i+1}. {producto.sku} - {producto.nombre}")
        print(f"   Stock Actual: {producto.stock_actual}")

        # Movimientos de inventario
        movimientos = (
            MovimientoInventario.query.filter(
                MovimientoInventario.producto_id == producto.id
            )
            .order_by(MovimientoInventario.creado_en)
            .all()
        )

        print(f"   Movimientos ({len(movimientos)}):")
        for mov in movimientos[:5]:
            print(f"     - {mov.tipo}: {mov.cantidad} ({mov.creado_en})")

        # Órdenes de compra
        oc_count = (
            OrdenCompraDetalle.query.join(OrdenCompra)
            .filter(
                OrdenCompraDetalle.producto_id == producto.id,
                OrdenCompra.estado.in_(["Confirmada", "Pendiente", "Entregada"]),
            )
            .count()
        )
        print(f"   Órdenes de Compra (Confirmada/Pendiente/Entregada): {oc_count}")

        # Facturas
        facturas = (
            FacturaDetalle.query.join(Factura)
            .filter(
                FacturaDetalle.producto_id == producto.id, Factura.estado != "Cancelada"
            )
            .with_entities(func.sum(FacturaDetalle.cantidad))
            .scalar()
            or 0
        )
        print(f"   Total en Facturas: {facturas}")
