from app import app
from src.models.inventario import Producto, MovimientoInventario
from src.models.compras import OrdenCompra, OrdenCompraDetalle, Factura, FacturaDetalle
from sqlalchemy import func

with app.app_context():
    productos = Producto.query.limit(5).all()

    print("\n=== COMPARATIVA DE DATOS ===\n")

    for producto in productos:
        print(f"\n{producto.sku} - {producto.nombre}")

        # Movimientos de "Entrada"
        entrada = (
            MovimientoInventario.query.filter(
                MovimientoInventario.producto_id == producto.id,
                MovimientoInventario.tipo == "Entrada",
            )
            .with_entities(func.sum(MovimientoInventario.cantidad))
            .scalar()
        ) or 0
        print(f"  Movimientos ENTRADA: {entrada}")

        # Facturas
        facturas = (
            FacturaDetalle.query.join(Factura)
            .filter(
                FacturaDetalle.producto_id == producto.id, Factura.estado != "Cancelada"
            )
            .with_entities(func.sum(FacturaDetalle.cantidad))
            .scalar()
        ) or 0
        print(f"  Facturas: {facturas}")

        # Órdenes de Compra (sin filtro de estado)
        oc_all = (
            OrdenCompraDetalle.query.join(OrdenCompra)
            .filter(OrdenCompraDetalle.producto_id == producto.id)
            .with_entities(func.sum(OrdenCompraDetalle.cantidad))
            .scalar()
        ) or 0
        print(f"  Órdenes Compra (todas): {oc_all}")

        # Órdenes de Compra (Confirmada, Pendiente, Entregada)
        oc_filtered = (
            OrdenCompraDetalle.query.join(OrdenCompra)
            .filter(
                OrdenCompraDetalle.producto_id == producto.id,
                OrdenCompra.estado.in_(["Confirmada", "Pendiente", "Entregada"]),
            )
            .with_entities(func.sum(OrdenCompraDetalle.cantidad))
            .scalar()
        ) or 0
        print(f"  Órdenes Compra (Conf/Pend/Entreg): {oc_filtered}")

        # Requisiciones entregadas
        req = (
            RequisicionDetalle.query.filter(
                RequisicionDetalle.producto_id == producto.id
            )
            .with_entities(func.sum(RequisicionDetalle.cantidad_entregada))
            .scalar()
        ) or 0
        print(f"  Requisiciones Entregadas: {req}")

        print(f"  ¿Entrada == Facturas? {entrada == facturas}")
