# Script para analizar trazabilidad de guantes con discrepancias
from app import app, db
from src.models.producto import Producto
from src.models.inventario import Entrada, SalidaInventario, MovimientoPEPS
from src.models.compras import OrdenCompra, DetalleOrden, Factura, DetalleFactura
from src.models.requisicion import Requisicion, DetalleRequisicion
from sqlalchemy import func, text

skus = ["PROD-034", "PROD-036", "PROD-037", "PROD-088"]

with app.app_context():
    for sku in skus:
        print("=" * 80)
        producto = Producto.query.filter_by(sku=sku).first()
        if not producto:
            print(f"PRODUCTO {sku}: NO ENCONTRADO")
            continue

        print(f"PRODUCTO: {sku} - {producto.nombre}")
        print(f"  ID: {producto.id}")
        print(f"  Stock Actual (sistema): {producto.stock_actual}")
        print(f"  Stock Minimo: {producto.stock_minimo}")
        print(f"  Costo Promedio: ${producto.costo_promedio}")
        print(f"  Costo Unitario: ${producto.costo_unitario}")
        print()

        # ENTRADAS DE INVENTARIO
        print("--- ENTRADAS DE INVENTARIO ---")
        entradas = (
            Entrada.query.filter_by(producto_id=producto.id)
            .order_by(Entrada.fecha)
            .all()
        )
        total_entradas = 0
        for e in entradas:
            obs = e.observaciones[:50] if e.observaciones else "-"
            print(
                f"  ID:{e.id} [{e.fecha}] Cant: {e.cantidad}, Costo: ${e.costo_unitario}, Estado: {e.estado}"
            )
            print(f"       Obs: {obs}")
            if e.estado in ["Recibida", "Entregada"]:
                total_entradas += float(e.cantidad)
        if not entradas:
            print("  (Sin entradas registradas)")
        print(f"  >>> TOTAL ENTRADAS EFECTIVAS: {total_entradas}")
        print()

        # SALIDAS DE INVENTARIO
        print("--- SALIDAS DE INVENTARIO ---")
        salidas = (
            SalidaInventario.query.filter_by(producto_id=producto.id)
            .order_by(SalidaInventario.fecha)
            .all()
        )
        total_salidas = 0
        for s in salidas:
            print(
                f"  ID:{s.id} [{s.fecha}] Cant: {s.cantidad}, Tipo: {s.tipo_salida}, Ref: {s.referencia}"
            )
            total_salidas += float(s.cantidad)
        if not salidas:
            print("  (Sin salidas registradas)")
        print(f"  >>> TOTAL SALIDAS: {total_salidas}")
        print()

        # REQUISICIONES (entregadas)
        print("--- REQUISICIONES ENTREGADAS ---")
        detalles_req = DetalleRequisicion.query.filter_by(producto_id=producto.id).all()
        total_req_entregadas = 0
        for dr in detalles_req:
            req = dr.requisicion
            if req and req.estado in ["Entregada", "Recibida"]:
                print(
                    f"  Req #{req.id} Folio:{req.folio} [{req.fecha}] Cant: {dr.cantidad}, Estado: {req.estado}"
                )
                total_req_entregadas += float(dr.cantidad)
        if not detalles_req:
            print("  (Sin requisiciones)")
        print(f"  >>> TOTAL POR REQUISICIONES ENTREGADAS: {total_req_entregadas}")
        print()

        # ORDENES DE COMPRA
        print("--- ORDENES DE COMPRA ---")
        detalles_oc = DetalleOrden.query.filter_by(producto_id=producto.id).all()
        for doc in detalles_oc:
            oc = doc.orden
            if oc:
                print(
                    f"  OC #{oc.id} Num:{oc.numero} [{oc.fecha}] Cant: {doc.cantidad}, Estado: {oc.estado}"
                )
        if not detalles_oc:
            print("  (Sin ordenes de compra)")
        print()

        # FACTURAS
        print("--- FACTURAS ---")
        detalles_fact = DetalleFactura.query.filter_by(producto_id=producto.id).all()
        total_facturas = 0
        for df in detalles_fact:
            fact = df.factura
            if fact:
                print(
                    f"  Factura #{fact.id} Num:{fact.numero_factura} [{fact.fecha_factura}] Cant: {df.cantidad}, Estado: {fact.estado}"
                )
                if fact.estado in ["Pagada", "Recibida", "Completada"]:
                    total_facturas += float(df.cantidad)
        if not detalles_fact:
            print("  (Sin facturas)")
        print(f"  >>> TOTAL POR FACTURAS: {total_facturas}")
        print()

        # MOVIMIENTOS PEPS
        print("--- MOVIMIENTOS PEPS (ultimos 10) ---")
        peps = (
            MovimientoPEPS.query.filter_by(producto_id=producto.id)
            .order_by(MovimientoPEPS.fecha_movimiento.desc())
            .limit(10)
            .all()
        )
        for p in peps:
            print(
                f"  [{p.fecha_movimiento}] Tipo: {p.tipo_movimiento}, Cant: {p.cantidad}, Disponible: {p.cantidad_disponible}, Costo: ${p.costo_unitario}"
            )
        if not peps:
            print("  (Sin movimientos PEPS)")
        print()

        # BALANCE CALCULADO
        balance = total_entradas - total_salidas
        print("=" * 40)
        print(f">>> RESUMEN PRODUCTO {sku}:")
        print(f"    Entradas efectivas: {total_entradas}")
        print(f"    Salidas registradas: {total_salidas}")
        print(f"    Balance calculado: {balance}")
        print(f"    Stock en sistema: {producto.stock_actual}")
        print(
            f"    DIFERENCIA (Sistema vs Balance): {float(producto.stock_actual) - balance}"
        )
        print("=" * 40)
        print()
