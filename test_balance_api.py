#!/usr/bin/env python3
"""Script para probar el endpoint de balance financiero"""
from app import create_app

app = create_app()

with app.app_context():
    from src.models.compras import Factura
    from src.models.requisiciones import Requisicion, RequisicionDetalle
    from src.models.inventario import Producto

    # Verificar facturas
    facturas = Factura.query.filter(Factura.estado == "Completada").all()
    total_facturas = sum(float(f.total or 0) for f in facturas)
    print(f"Facturas Completadas: {len(facturas)}, Total: ${total_facturas:,.2f}")

    # Verificar requisiciones con los estados corregidos
    estados_validos = [
        "Entregada",
        "entregada",
        "Completada",
        "completada",
        "Recibida",
        "recibida",
    ]
    requisiciones = Requisicion.query.filter(
        Requisicion.estado.in_(estados_validos)
    ).all()
    print(f"Requisiciones encontradas: {len(requisiciones)}")

    # Calcular total
    total_requisiciones = 0
    for req in requisiciones:
        for detalle in req.detalles:
            cantidad = float(
                detalle.cantidad_entregada or detalle.cantidad_solicitada or 0
            )
            producto = Producto.query.get(detalle.producto_id)
            if producto:
                costo = float(producto.costo_promedio or producto.costo_unitario or 0)
                total_requisiciones += cantidad * costo

    print(f"Total requisiciones: ${total_requisiciones:,.2f}")
    print(f"Balance: ${(total_facturas - total_requisiciones):,.2f}")
