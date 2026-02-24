"""
Análisis detallado del flujo de inventario para un producto específico
Validar si la fórmula es correcta: OC-INICIAL + OC posteriores - Requisiciones = Stock Final
"""

import logging
from app import app, db
from src.models.inventario import Producto
from src.models.compras import OrdenCompra, OrdenCompraDetalle
from src.models.requisiciones import Requisicion, RequisicionDetalle
from datetime import datetime

# Suprimir logs
logging.getLogger("sqlalchemy.engine").setLevel(logging.CRITICAL)

print("=" * 140)
print("ANÁLISIS DETALLADO DE FLUJO DE INVENTARIO - PRODUCTO PROD-002")
print("=" * 140)
print()

with app.app_context():
    # 1. Obtener el producto
    prod = Producto.query.filter_by(sku="PROD-002").first()

    if not prod:
        print("[ERROR] Producto PROD-002 no encontrado")
        exit(1)

    print("PRODUCTO ANALIZADO:")
    print("-" * 140)
    print(f"SKU: {prod.sku}")
    print(f"Nombre: {prod.nombre}")
    print(f"Stock Actual en BD: {prod.stock_actual}")
    print()

    # 2. Obtener todas las OC que contienen este producto
    print("=" * 140)
    print("1. ÓRDENES DE COMPRA (OC)")
    print("=" * 140)
    print()

    oc_detalles = (
        db.session.query(OrdenCompra, OrdenCompraDetalle)
        .join(OrdenCompraDetalle, OrdenCompra.id == OrdenCompraDetalle.orden_compra_id)
        .filter(OrdenCompraDetalle.producto_id == prod.id)
        .order_by(OrdenCompra.fecha_creacion)
        .all()
    )

    if not oc_detalles:
        print("[INFO] No hay órdenes de compra para este producto")
        total_oc = 0
    else:
        print(f"Total de órdenes de compra encontradas: {len(oc_detalles)}")
        print()
        print("Detalle:")
        print("-" * 140)
        print(
            f"{'OC':<12} {'Proveedor':<30} {'Fecha':<15} {'Cantidad':<12} {'Precio Unit.':<15} {'Monto':<15} {'Estado':<15}"
        )
        print("-" * 140)

        total_oc = 0
        for oc, detalle in oc_detalles:
            cant = float(detalle.cantidad) if detalle.cantidad else 0
            precio = float(detalle.costo_unitario) if detalle.costo_unitario else 0
            monto = cant * precio
            total_oc += cant

            print(
                f"{oc.numero:<12} {(oc.proveedor.nombre if oc.proveedor else 'N/A'):<30} "
                f"{oc.fecha_creacion.strftime('%d/%m/%Y') if oc.fecha_creacion else 'N/A':<15} "
                f"{cant:<12.2f} ${precio:<14.6f} ${monto:<14.2f} {oc.estado:<15}"
            )

        print()
        print(f"TOTAL RECIBIDO POR OC: {total_oc} unidades")
        print()

    # 3. Obtener todas las requisiciones entregadas
    print("=" * 140)
    print("2. REQUISICIONES ENTREGADAS")
    print("=" * 140)
    print()

    req_detalles = (
        db.session.query(Requisicion, RequisicionDetalle)
        .join(RequisicionDetalle, Requisicion.id == RequisicionDetalle.requisicion_id)
        .filter(
            RequisicionDetalle.producto_id == prod.id, Requisicion.estado == "Entregada"
        )
        .order_by(Requisicion.fecha_entrega)
        .all()
    )

    if not req_detalles:
        print("[INFO] No hay requisiciones entregadas para este producto")
        total_entregado = 0
    else:
        print(f"Total de requisiciones entregadas encontradas: {len(req_detalles)}")
        print()
        print("Detalle:")
        print("-" * 140)
        print(
            f"{'Requisición':<20} {'Fecha Entrega':<15} {'Solicitado':<15} {'Entregado':<15}"
        )
        print("-" * 140)

        total_entregado = 0
        for req, detalle in req_detalles:
            cant_sol = (
                float(detalle.cantidad_solicitada) if detalle.cantidad_solicitada else 0
            )
            cant_ent = (
                float(detalle.cantidad_entregada) if detalle.cantidad_entregada else 0
            )
            total_entregado += cant_ent

            print(
                f"{req.numero:<20} {req.fecha_entrega.strftime('%d/%m/%Y') if req.fecha_entrega else 'N/A':<15} "
                f"{cant_sol:<15.2f} {cant_ent:<15.2f}"
            )

        print()
        print(f"TOTAL ENTREGADO EN REQUISICIONES: {total_entregado} unidades")
        print()

    # 4. Calcular inventario teórico
    print("=" * 140)
    print("3. CÁLCULO DEL INVENTARIO TEÓRICO")
    print("=" * 140)
    print()

    # Obtener OC-INICIAL (la primera OC de enero 2025)
    oc_inicial = None
    oc_inicial_cantidad = 0

    for oc, detalle in oc_detalles:
        if oc.fecha_orden.year == 2025 and oc.fecha_orden.month == 1:
            oc_inicial = oc
            oc_inicial_cantidad = float(detalle.cantidad) if detalle.cantidad else 0
            break

    # Si no encontró, usar la primera
    if not oc_inicial and oc_detalles:
        oc_inicial, detalle = oc_detalles[0]
        oc_inicial_cantidad = float(detalle.cantidad) if detalle.cantidad else 0

    if oc_inicial:
        print(f"OC-INICIAL (PROVEEDOR INICIAL): {oc_inicial.numero}")
        print(f"  Fecha: {oc_inicial.fecha_orden.strftime('%d/%m/%Y')}")
        print(f"  Cantidad: {oc_inicial_cantidad}")
        print(
            f"  Proveedor: {oc_inicial.proveedor.nombre if oc_inicial.proveedor else 'N/A'}"
        )
        print()

    # Calcular OC posteriores a la inicial
    oc_posteriores = total_oc - oc_inicial_cantidad if oc_inicial else total_oc

    print(
        "FÓRMULA: OC-INICIAL + OC Posteriores - Requisiciones Entregadas = Stock Teórico"
    )
    print()
    print(f"  OC-INICIAL: {oc_inicial_cantidad}")
    print(f"  + OC Posteriores: {oc_posteriores}")
    print(f"  - Requisiciones Entregadas: {total_entregado}")
    print(
        f"  = Stock Teórico: {oc_inicial_cantidad + oc_posteriores - total_entregado}"
    )
    print()

    stock_teorico = oc_inicial_cantidad + oc_posteriores - total_entregado
    stock_actual_bd = float(prod.stock_actual) if prod.stock_actual else 0

    print("=" * 140)
    print("4. COMPARACIÓN CON BASE DE DATOS")
    print("=" * 140)
    print()
    print(f"Stock Teórico (calculado): {stock_teorico}")
    print(f"Stock Actual en BD: {stock_actual_bd}")
    print(f"Diferencia: {stock_teorico - stock_actual_bd}")
    print()

    if abs(stock_teorico - stock_actual_bd) > 0.01:
        print("[ALERTA] DISCREPANCIA ENCONTRADA")
        print()
        print("Posibles causas:")
        print("  1. No todas las requisiciones están marcadas como 'Entregada'")
        print("  2. Hay requisiciones que no se registraron correctamente")
        print("  3. Hay órdenes de compra que no se registraron correctamente")
        print("  4. Hay ajustes manuales no documentados")
    else:
        print("[OK] Stock teórico coincide con BD")

    print()
