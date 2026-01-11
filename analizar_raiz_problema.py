#!/usr/bin/env python3
"""Analizar la raíz del problema de discrepancia"""

from app import app
from src.models.inventario import Producto
from src.models.requisiciones import Requisicion, RequisicionDetalle
from src.models.trazabilidad_fifo import TrazabilidadLotesFifo

with app.app_context():
    # Analizar PROD-075
    prod = Producto.query.get(75)
    print(f"\nPROD-075: {prod.nombre}")
    print(f"  stock_actual en table: {prod.stock_actual}")

    # Ver los lotes
    lotes = TrazabilidadLotesFifo.query.filter_by(producto_id=75).all()
    total_inicial = sum(l.cantidad_inicial for l in lotes)
    total_distribuido = sum(l.cantidad_distribuida for l in lotes)
    total_disponible = sum(l.cantidad_disponible for l in lotes)

    print(f"  FIFO totales:")
    print(f"    - cantidad_inicial: {total_inicial}")
    print(f"    - cantidad_distribuida: {total_distribuido}")
    print(f"    - cantidad_disponible: {total_disponible}")
    print(f"  Ecuación: {total_inicial} - {total_distribuido} = {total_disponible}")
    print()

    # Ver requisiciones
    requisiciones = Requisicion.query.filter(
        Requisicion.detalles_requisicion.any()
    ).all()

    # Búsqueda más simple
    from sqlalchemy import text

    result = app.db.session.execute(
        text(
            """
        SELECT COUNT(*), COALESCE(SUM(cantidad), 0) as total_cantidad
        FROM detalles_requisicion 
        WHERE producto_id = 75
        """
        )
    )
    count, total_qty = result.fetchone()
    print(
        f"  Requisiciones registradas: {count} movimientos, {total_qty} unidades distribuidas"
    )
    print()
    print(f"  ANÁLISIS:")
    print(
        f"    Si stock_actual ({prod.stock_actual}) DEBE IGUALAR a cantidad_disponible ({total_disponible})"
    )
    print(f"    Diferencia: {prod.stock_actual - total_disponible} (stock < FIFO)")
    print()
    print(f"  POSIBLE CAUSA:")
    if prod.stock_actual < total_disponible:
        print(
            f"    - El stock_actual ({prod.stock_actual}) es MENOR que FIFO ({total_disponible})"
        )
        print(f"    - Esto sugiere que hubo distribuciones NO registradas en FIFO")
        print(
            f"    - O que el stock_actual fue reducido sin actualizar cantidad_distribuida"
        )
    else:
        print(
            f"    - El stock_actual ({prod.stock_actual}) es MAYOR que FIFO ({total_disponible})"
        )
        print(f"    - Esto sugiere que falta inventario inicial en FIFO")
