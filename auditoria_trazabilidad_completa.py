"""
AUDITORIA DE TRAZABILIDAD COMPLETA
Verifica: Inventario Inicial + Compras - Requisiciones Entregadas = Inventario Actual
"""

from app import app, db
from src.models.inventario import Producto
from src.models.compras import OrdenCompra, OrdenCompraDetalle
from src.models.requisiciones import Requisicion, RequisicionDetalle
from sqlalchemy import text
import sys


def auditar_trazabilidad():
    """Auditoria completa de trazabilidad de inventario"""
    with app.app_context():
        print("\n" + "=" * 100)
        print("AUDITORIA DE TRAZABILIDAD COMPLETA - SISTEMA DE INVENTARIO")
        print("=" * 100)

        # 1. Obtener todos los productos
        productos = Producto.query.filter_by(activo=True).all()
        print(f"\n[1] Total de productos activos: {len(productos)}")

        # 2. Obtener todas las órdenes de compra
        ordenes = OrdenCompra.query.all()
        print(f"[2] Total de órdenes de compra: {len(ordenes)}")
        for orden in ordenes:
            print(
                f"    - Orden {orden.numero}: {orden.fecha_creacion} ({len(orden.detalles)} líneas)"
            )

        # 3. Obtener todas las requisiciones con entregas
        requisiciones = Requisicion.query.all()
        print(f"\n[3] Total de requisiciones: {len(requisiciones)}")
        entregas_count = db.session.query(
            text("COUNT(*) as cnt FROM entregas")
        ).scalar()
        print(f"[4] Total de entregas procesadas: {entregas_count}")

        # 4. Auditoria por producto
        print("\n" + "=" * 100)
        print("AUDITORIA POR PRODUCTO - TRAZABILIDAD DETALLADA")
        print("=" * 100)

        discrepancias = []
        productos_ok = 0

        for producto in productos:
            # Inventario inicial (stock mínimo como base, será actualizado según BD)
            inv_inicial = producto.stock_minimo  # Valor base para comparación

            # Sumar compras de todas las órdenes
            compras = (
                db.session.query(
                    text(
                        """
                SELECT COALESCE(SUM(CAST(ocd.cantidad AS FLOAT)), 0) as total
                FROM ordenes_compra_detalle ocd
                WHERE ocd.producto_id = :prod_id
            """
                    )
                )
                .params(prod_id=producto.id)
                .scalar()
            )

            # Sumar requisiciones entregadas
            entregas = (
                db.session.query(
                    text(
                        """
                SELECT COALESCE(SUM(CAST(dr.cantidad_entregada AS FLOAT)), 0) as total
                FROM entregas e
                JOIN detalles_requisicion dr ON e.detalle_requisicion_id = dr.id
                WHERE dr.producto_id = :prod_id AND e.estado = 'entregado'
            """
                    )
                )
                .params(prod_id=producto.id)
                .scalar()
            )

            # Calcular inventario esperado
            inv_esperado = inv_inicial + compras - entregas
            inv_actual = producto.stock_actual

            # Calcular diferencia
            diferencia = inv_actual - inv_esperado

            # Evaluar resultado
            status = "✅" if abs(diferencia) < 0.01 else "❌"

            if abs(diferencia) >= 0.01:
                discrepancias.append(
                    {
                        "producto_id": producto.id,
                        "nombre": producto.nombre,
                        "sku": producto.sku,
                        "inv_inicial": inv_inicial,
                        "compras": compras,
                        "entregas": entregas,
                        "inv_esperado": inv_esperado,
                        "inv_actual": inv_actual,
                        "diferencia": diferencia,
                    }
                )
            else:
                productos_ok += 1

            # Solo mostrar productos con movimientos
            if compras > 0 or entregas > 0:
                print(
                    f"\n{status} PRODUCTO: {producto.nombre} (ID: {producto.id}, SKU: {producto.sku})"
                )
                print(f"   Inventario Inicial:          {inv_inicial:>10.2f}")
                print(f"   + Compras (9 órdenes):       {compras:>10.2f}")
                print(f"   - Requisiciones Entregadas: {entregas:>10.2f}")
                print(f"   {'─'*50}")
                print(f"   = Inventario Esperado:       {inv_esperado:>10.2f}")
                print(f"   Inventario Actual en BD:     {inv_actual:>10.2f}")
                print(f"   DIFERENCIA:                  {diferencia:>10.2f} {status}")

        # 5. Resumen de órdenes de compra
        print("\n" + "=" * 100)
        print("DETALLE DE ÓRDENES DE COMPRA (9 ORDENES)")
        print("=" * 100)

        total_compras = 0
        for orden in ordenes:
            print(f"\nOrden #{orden.numero}")
            print(f"  Fecha: {orden.fecha_creacion}")
            print(
                f"  Proveedor: {orden.proveedor.nombre if orden.proveedor else 'N/A'}"
            )
            print(f"  Estado: {orden.estado}")
            subtotal_orden = 0
            for detalle in orden.detalles:
                subtotal_orden += float(detalle.cantidad)
                print(
                    f"    - {detalle.producto.nombre}: {float(detalle.cantidad)} {detalle.producto.unidad_medida.codigo if detalle.producto.unidad_medida else 'Un'}"
                )
            print(f"  Total unidades en orden: {subtotal_orden}")
            total_compras += subtotal_orden

        print(f"\n{'─'*100}")
        print(f"TOTAL DE UNIDADES COMPRADAS (9 ÓRDENES): {total_compras}")

        # 6. Resumen de requisiciones entregadas
        print("\n" + "=" * 100)
        print("DETALLE DE REQUISICIONES ENTREGADAS")
        print("=" * 100)

        total_entregas = 0
        requisiciones_entregadas = db.session.query(
            text(
                """
            SELECT r.id, r.numero, r.fecha_solicitud, r.solicitante,
                   SUM(CAST(dr.cantidad_entregada AS FLOAT)) as total_entregado
            FROM entregas e
            JOIN detalles_requisicion dr ON e.detalle_requisicion_id = dr.id
            JOIN requisiciones r ON dr.requisicion_id = r.id
            WHERE e.estado = 'entregado'
            GROUP BY r.id, r.numero, r.fecha_solicitud, r.solicitante
            ORDER BY r.fecha_solicitud
        """
            )
        ).fetchall()

        for req in requisiciones_entregadas:
            print(f"\nRequisición #{req[1]}")
            print(f"  Fecha: {req[2]}")
            print(f"  Solicitante: {req[3]}")
            print(f"  Total entregado: {float(req[4])}")
            total_entregas += float(req[4])

        print(f"\n{'─'*100}")
        print(f"TOTAL DE UNIDADES ENTREGADAS: {total_entregas}")

        # 7. Resumen general
        print("\n" + "=" * 100)
        print("RESUMEN GENERAL DE AUDITORIA")
        print("=" * 100)

        total_inv_inicial = db.session.query(
            text(
                """
            SELECT COALESCE(SUM(CAST(stock_minimo AS FLOAT)), 0) as total
            FROM productos WHERE activo = 1
        """
            )
        ).scalar()

        total_inv_actual = db.session.query(
            text(
                """
            SELECT COALESCE(SUM(CAST(stock_actual AS FLOAT)), 0) as total
            FROM productos WHERE activo = 1
        """
            )
        ).scalar()

        print(
            f"\nInventario Inicial (Base):           {total_inv_inicial:>12.2f} unidades"
        )
        print(f"+ Total Compras (9 órdenes):         {total_compras:>12.2f} unidades")
        print(f"- Total Entregas:                    {total_entregas:>12.2f} unidades")
        print(f"{'─'*60}")
        print(
            f"= Inventario Esperado:               {(total_inv_inicial + total_compras - total_entregas):>12.2f} unidades"
        )
        print(
            f"Inventario Actual en BD:             {total_inv_actual:>12.2f} unidades"
        )

        diferencia_total = total_inv_actual - (
            total_inv_inicial + total_compras - total_entregas
        )
        print(f"\n{'─'*60}")
        print(
            f"DIFERENCIA TOTAL:                    {diferencia_total:>12.2f} unidades"
        )

        if abs(diferencia_total) < 0.01:
            print("\n✅ AUDITORIA EXITOSA: EL INVENTARIO ESTÁ CORRECTAMENTE RASTREADO")
        else:
            print(
                f"\n❌ ADVERTENCIA: Hay una diferencia de {diferencia_total} unidades"
            )

        # 8. Reporte de discrepancias
        if discrepancias:
            print("\n" + "=" * 100)
            print(f"⚠️  DISCREPANCIAS ENCONTRADAS: {len(discrepancias)}")
            print("=" * 100)
            for disc in discrepancias:
                print(
                    f"\n❌ {disc['nombre']} (ID: {disc['producto_id']}, SKU: {disc['sku']})"
                )
                print(f"   Inv. Inicial: {disc['inv_inicial']}")
                print(f"   + Compras: {disc['compras']}")
                print(f"   - Entregas: {disc['entregas']}")
                print(f"   = Esperado: {disc['inv_esperado']}")
                print(f"   Actual: {disc['inv_actual']}")
                print(f"   DIFERENCIA: {disc['diferencia']}")
        else:
            print(f"\n✅ PRODUCTOS VERIFICADOS SIN DISCREPANCIAS: {productos_ok}")

        print("\n" + "=" * 100)
        print("FIN DE AUDITORIA")
        print("=" * 100 + "\n")


if __name__ == "__main__":
    try:
        auditar_trazabilidad()
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        import traceback

        traceback.print_exc()
        sys.exit(1)
