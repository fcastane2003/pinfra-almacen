"""
Diagnóstico detallado de por qué OC-INICIAL y OC/FACTURAS tienen los mismos valores
para la mayoría de productos
"""

from app import app, db
from src.models.productos import Producto
from src.models.ordenes_compra import OrdenCompra, OrdenCompraDetalle
from src.models.facturas import Factura, FacturaDetalle
from src.models.movimientos_inventario import MovimientoInventario
from sqlalchemy import func

with app.app_context():
    print("\n" + "=" * 100)
    print("DIAGNÓSTICO PROFUNDO: OC-INICIAL vs OC/FACTURAS")
    print("=" * 100)

    # Examinar PROD-001 en detalle
    prod = Producto.query.filter_by(codigo="PROD-001").first()
    if prod:
        print(f"\n{'='*50}")
        print(f"PRODUCTO: {prod.codigo} - {prod.nombre}")
        print(f"{'='*50}")

        # 1. Órdenes de Compra Detalle
        print("\n1. ÓRDENES DE COMPRA DETALLE (todas):")
        oc_records = (
            OrdenCompraDetalle.query.join(OrdenCompra)
            .filter(OrdenCompraDetalle.producto_id == prod.id)
            .all()
        )
        print(f"   Total OCD records: {len(oc_records)}")
        for rec in oc_records:
            print(
                f"   - OC#{rec.orden_compra_id}: cantidad={rec.cantidad}, "
                + f"OC.estado={rec.orden_compra.estado}"
            )

        oc_total = (
            OrdenCompraDetalle.query.join(OrdenCompra)
            .filter(OrdenCompraDetalle.producto_id == prod.id)
            .with_entities(func.sum(OrdenCompraDetalle.cantidad))
            .scalar()
        ) or 0
        print(f"   TOTAL OC-INICIAL: {oc_total}")

        # 2. Facturas Detalle
        print("\n2. FACTURAS DETALLE:")
        fact_records = (
            FacturaDetalle.query.join(Factura)
            .filter(
                FacturaDetalle.producto_id == prod.id, Factura.estado != "Cancelada"
            )
            .all()
        )
        print(f"   Total Factura records: {len(fact_records)}")
        for rec in fact_records:
            print(
                f"   - Factura#{rec.factura_id}: cantidad={rec.cantidad}, "
                + f"Factura.estado={rec.factura.estado}"
            )

        fact_total = (
            FacturaDetalle.query.join(Factura)
            .filter(
                FacturaDetalle.producto_id == prod.id, Factura.estado != "Cancelada"
            )
            .with_entities(func.sum(FacturaDetalle.cantidad))
            .scalar()
        ) or 0
        print(f"   TOTAL OC/FACTURAS: {fact_total}")

        # 3. Movimientos de Entrada
        print("\n3. MOVIMIENTOS DE ENTRADA:")
        mov_records = MovimientoInventario.query.filter(
            MovimientoInventario.producto_id == prod.id,
            MovimientoInventario.tipo == "Entrada",
        ).all()
        print(f"   Total Movement records: {len(mov_records)}")
        for rec in mov_records:
            print(
                f"   - Mov#{rec.id}: cantidad={rec.cantidad}, "
                + f"tipo={rec.tipo}, fecha={rec.creado_en}"
            )

        mov_total = (
            MovimientoInventario.query.filter(
                MovimientoInventario.producto_id == prod.id,
                MovimientoInventario.tipo == "Entrada",
            )
            .with_entities(func.sum(MovimientoInventario.cantidad))
            .scalar()
        ) or 0
        print(f"   TOTAL MOVIMIENTOS: {mov_total}")

        print("\n" + "=" * 50)
        print("CONCLUSIÓN:")
        print(f"  OC-INICIAL (OCD):     {oc_total}")
        print(f"  OC/FACTURAS (FD):     {fact_total}")
        print(f"  MOVIMIENTOS (Entrada): {mov_total}")
        print("=" * 50)

        if oc_total == fact_total:
            print("\n⚠️  OC-INICIAL = OC/FACTURAS (mismo valor)")
            print("\nPOSIBLES CAUSAS:")
            print("1. Las OC y Facturas registran la MISMA transacción")
            print("2. Todas las OC generan Facturas (relación 1:1)")
            print("3. No hay órdenes sin factura")
            print("\nSOLUCIÓN:")
            print("- Usar OC-INICIAL para contabilizar Órdenes de Compra")
            print("- Usar OC/FACTURAS para contabilizar lo realmente recibido")
            print("- Si son iguales, probablemente OC = cantidad ordenada")
            print("  y Facturas = cantidad facturada/recibida")
