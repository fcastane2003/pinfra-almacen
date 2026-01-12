#!/usr/bin/env python
# coding: utf-8
import sys, os

sys.stdout.reconfigure(encoding="utf-8") if hasattr(sys.stdout, "reconfigure") else None
import logging

logging.getLogger("flask").setLevel(logging.CRITICAL)
logging.getLogger("werkzeug").setLevel(logging.CRITICAL)
logging.getLogger("sqlalchemy").setLevel(logging.CRITICAL)
from app import create_app, db
from src.models import Requisicion, RequisicionDetalle, Producto

app = create_app()
with app.app_context():
    requisiciones = Requisicion.query.filter(
        Requisicion.numero.in_(
            [
                "REQ-070126-001",
                "REQ-070126-002",
                "REQ-070126-003",
                "REQ-070126-004",
                "REQ-070126-005",
                "REQ-070126-006",
                "REQ-070126-007",
            ]
        )
    ).all()
    print("\n" + "=" * 100)
    print(" PROCESANDO REQUISICIONES DEL 07/01/2026 - DESCUENTO DE INVENTARIO")
    print("=" * 100)
    print(f"\n[OK] Requisiciones encontradas: {len(requisiciones)}\n")
    movimientos = []
    total_productos = 0
    for req in requisiciones:
        print(f"\n[{req.numero}] Estado: {req.estado}")
        detalles = RequisicionDetalle.query.filter_by(requisicion_id=req.id).all()
        if not detalles:
            print("  -> Sin productos")
            continue
        for det in detalles:
            prod = Producto.query.get(det.producto_id)
            if prod:
                stock_ant = prod.stock_actual
                cantidad = (
                    det.cantidad_entregada
                    if det.cantidad_entregada
                    else det.cantidad_solicitada
                )
                prod.stock_actual = float(stock_ant) - float(cantidad)
                movimientos.append(
                    {
                        "req": req.numero,
                        "sku": prod.sku,
                        "nombre": prod.nombre,
                        "qty": cantidad,
                        "antes": float(stock_ant),
                        "despues": float(prod.stock_actual),
                    }
                )
                total_productos += 1
                print(
                    f"  |- {prod.sku:<12} | {prod.nombre[:45]:<45} | Qty: {float(cantidad):<6.1f} | {float(stock_ant):>8.1f} -> {float(prod.stock_actual):>8.1f}"
                )
    try:
        db.session.commit()
        print("\n" + "=" * 100)
        print(f"[OK] CAMBIOS GUARDADOS EXITOSAMENTE")
        print(f"  * Total movimientos procesados: {len(movimientos)}")
        print(f"  * Total productos descargados: {total_productos}")
        print("=" * 100)
        print("\n RESUMEN DETALLADO:\n")
        for i, mov in enumerate(movimientos, 1):
            print(
                f"{i:2d}. {mov['req']:<18} | {mov['sku']:<12} | {mov['nombre'][:40]:<40} | Qty: {float(mov['qty']):<5.1f} | Stock: {mov['antes']:>8.1f} -> {mov['despues']:>8.1f}"
            )
        print(f"\n[OK] Proceso completado satisfactoriamente\n")
    except Exception as e:
        db.session.rollback()
        print(f"\n[ERROR] No se guardaron cambios: {str(e)}\n")
        sys.exit(1)
