from app import app, db
from src.models.productos import Producto
from src.models.ordenes_compra import OrdenCompra, OrdenCompraDetalle
from src.models.facturas import Factura, FacturaDetalle
from src.models.requisiciones import Requisicion, RequisicionDetalle
from sqlalchemy import func

with app.app_context():
    # Verificar primeros 5 productos
    productos = Producto.query.limit(5).all()

    print("\n" + "=" * 80)
    print("COMPARATIVA: OC-INICIAL vs OC/FACTURAS (CORRECCIÓN)")
    print("=" * 80)

    for prod in productos:
        print(f"\n{prod.codigo} - {prod.nombre}")
        print("-" * 60)

        # OC-INICIAL: Órdenes de Compra Detalle (SIN filtro de estado)
        oc_inicial = (
            OrdenCompraDetalle.query.join(OrdenCompra)
            .filter(OrdenCompraDetalle.producto_id == prod.id)
            .with_entities(func.sum(OrdenCompraDetalle.cantidad))
            .scalar()
        ) or 0

        # OC/FACTURAS: FacturaDetalle (datos reales de facturas)
        total_facturas = (
            FacturaDetalle.query.join(Factura)
            .filter(
                FacturaDetalle.producto_id == prod.id, Factura.estado != "Cancelada"
            )
            .with_entities(func.sum(FacturaDetalle.cantidad))
            .scalar()
        ) or 0

        # Requisiciones entregadas
        total_req = (
            RequisicionDetalle.query.join(Requisicion)
            .filter(
                RequisicionDetalle.producto_id == prod.id,
                Requisicion.estado == "Entregada",
            )
            .with_entities(func.sum(RequisicionDetalle.cantidad_entregada))
            .scalar()
        ) or 0

        # Cálculos
        stock_calculado = total_facturas - total_req
        stock_actual = prod.stock_actual
        diferencia = stock_actual - stock_calculado

        print(f"OC-INICIAL (Órdenes Compra):     {oc_inicial:>8}")
        print(f"OC/FACTURAS (Facturas):          {total_facturas:>8}")
        print(f"Requisiciones Entregadas:        {total_req:>8}")
        print(f"Stock Calculado (Fact - Req):    {stock_calculado:>8}")
        print(f"Stock Actual (BD):               {stock_actual:>8}")
        print(f"Diferencia:                      {diferencia:>8}")

        # Validaciones
        if oc_inicial == total_facturas:
            print("⚠️  IGUAL: OC-INICIAL == OC/FACTURAS (posible duplicación)")
        elif oc_inicial != total_facturas:
            print("✅ DIFERENTE: OC-INICIAL != OC/FACTURAS (correcto)")
