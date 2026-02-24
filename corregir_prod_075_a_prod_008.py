"""
Script para corregir PROD-075 duplicado -> PROD-008
Actualiza todas las referencias de PROD-075 a PROD-008 en:
1. Órdenes de Compra Detalle
2. Requisiciones Detalle
3. Requisiciones Detalle Lotes
"""

from app import db, create_app
from src.models.inventario import Producto
from src.models.compras import OrdenCompraDetalle
from src.models.requisiciones import RequisicionDetalle, RequisicionDetalleLote


def main():
    app = create_app()
    with app.app_context():
        print("[*] Iniciando corrección de PROD-075 -> PROD-008\n")

        # Verificar que ambos productos existen
        prod_075 = Producto.query.filter_by(sku="PROD-075").first()
        prod_008 = Producto.query.filter_by(sku="PROD-008").first()

        if not prod_075:
            print("[ERROR] PROD-075 no existe en la BD")
            return

        if not prod_008:
            print("[ERROR] PROD-008 no existe en la BD")
            return

        print(f"[OK] PROD-075 ID={prod_075.id}, Nombre={prod_075.nombre}")
        print(f"[OK] PROD-008 ID={prod_008.id}, Nombre={prod_008.nombre}\n")

        # ============================================
        # 1. CORREGIR ÓRDENES DE COMPRA DETALLE
        # ============================================
        print("[1] Corrigiendo Órdenes de Compra Detalle...")
        oc_detalles = OrdenCompraDetalle.query.filter_by(producto_id=prod_075.id).all()

        if oc_detalles:
            print(f"    Encontrados {len(oc_detalles)} detalles de OC con PROD-075")
            for detalle in oc_detalles:
                cantidad_anterior = detalle.cantidad
                print(
                    f"    - OC ID={detalle.orden_compra_id}, Cantidad={cantidad_anterior}"
                )
                detalle.producto_id = prod_008.id

            db.session.commit()
            print(f"    [OK] {len(oc_detalles)} registros actualizados en OC Detalle\n")
        else:
            print("    [OK] No hay detalles de OC con PROD-075\n")

        # ============================================
        # 2. CORREGIR REQUISICIONES DETALLE
        # ============================================
        print("[2] Corrigiendo Requisiciones Detalle...")
        req_detalles = RequisicionDetalle.query.filter_by(producto_id=prod_075.id).all()

        if req_detalles:
            print(
                f"    Encontrados {len(req_detalles)} detalles de Requisición con PROD-075"
            )
            for detalle in req_detalles:
                print(
                    f"    - REQ ID={detalle.requisicion_id}, Solicitado={detalle.cantidad_solicitada}, Entregado={detalle.cantidad_entregada}"
                )
                detalle.producto_id = prod_008.id

            db.session.commit()
            print(
                f"    [OK] {len(req_detalles)} registros actualizados en Requisición Detalle\n"
            )
        else:
            print("    [OK] No hay detalles de Requisición con PROD-075\n")

        # ============================================
        # 3. CORREGIR REQUISICIONES DETALLE LOTES
        # ============================================
        print("[3] Corrigiendo Requisiciones Detalle Lotes...")
        req_lotes = RequisicionDetalleLote.query.filter_by(
            producto_id=prod_075.id
        ).all()

        if req_lotes:
            print(f"    Encontrados {len(req_lotes)} registros de Lotes con PROD-075")
            for lote in req_lotes:
                print(
                    f"    - REQ ID={lote.requisicion_id}, Cantidad Consumida={lote.cantidad_consumida}"
                )
                lote.producto_id = prod_008.id

            db.session.commit()
            print(
                f"    [OK] {len(req_lotes)} registros actualizados en Requisición Detalle Lotes\n"
            )
        else:
            print("    [OK] No hay lotes con PROD-075\n")

        # ============================================
        # 4. RECALCULAR STOCK DE PROD-008
        # ============================================
        print("[4] Recalculando Stock de PROD-008...")

        from sqlalchemy import func

        # Sumar entradas desde OC (OC-INICIAL + OC/FACTURAS)
        oc_total = (
            db.session.query(func.sum(OrdenCompraDetalle.cantidad))
            .filter(OrdenCompraDetalle.producto_id == prod_008.id)
            .scalar()
            or 0
        )

        # Sumar requisiciones entregadas
        req_total = (
            db.session.query(func.sum(RequisicionDetalle.cantidad_entregada))
            .filter(RequisicionDetalle.producto_id == prod_008.id)
            .scalar()
            or 0
        )

        # Calcular nuevo stock
        stock_calculado = float(oc_total) - float(req_total)

        print(f"    OC Total (Entradas): {oc_total}")
        print(f"    Requisiciones Total (Salidas): {req_total}")
        print(f"    Stock Calculado: {stock_calculado}")

        # Actualizar stock_actual
        prod_008.stock_actual = stock_calculado
        db.session.commit()

        print(f"    [OK] Stock de PROD-008 actualizado a {stock_calculado}\n")

        # ============================================
        # 5. RESUMEN FINAL
        # ============================================
        print("=" * 60)
        print("RESUMEN DE CORRECCIONES")
        print("=" * 60)
        print(f"Detalles de OC corregidos: {len(oc_detalles)}")
        print(f"Detalles de Requisición corregidos: {len(req_detalles)}")
        print(f"Lotes de Requisición corregidos: {len(req_lotes)}")
        print(f"\nProducto PROD-008:")
        print(f"  - Stock Anterior: {prod_008.stock_actual - stock_calculado}")
        print(f"  - Stock Nuevo: {prod_008.stock_actual}")
        print(
            f"  - Diferencia: +{stock_calculado - (prod_008.stock_actual - stock_calculado)}"
        )
        print("=" * 60)
        print("[COMPLETADO] Corrección de PROD-075 -> PROD-008 finalizada")


if __name__ == "__main__":
    main()
