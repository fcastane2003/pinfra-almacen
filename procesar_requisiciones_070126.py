#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para procesar las 7 requisiciones del 07/01/2026
Descontar sus productos del inventario
"""

from app import create_app
from src.models import Requisicion, RequisicionDetalle, Producto
from src.models import db


def procesar_requisiciones_070126():
    app = create_app()
    with app.app_context():
        # Buscar las 7 requisiciones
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

        print("=" * 80)
        print("PROCESANDO REQUISICIONES DEL 07/01/2026")
        print("=" * 80)
        print(f"Requisiciones encontradas: {len(requisiciones)}\n")

        movimientos = []

        # Procesar cada requisición
        for req in requisiciones:
            print(f"\n[REQ] {req.numero} - {req.estado}")

            # Obtener detalles
            detalles = RequisicionDetalle.query.filter_by(requisicion_id=req.id).all()

            if not detalles:
                print("  (sin productos)")
                continue

            for det in detalles:
                producto = Producto.query.get(det.producto_id)
                cantidad = det.cantidad

                if producto:
                    stock_anterior = producto.stock_actual
                    # Descontar
                    producto.stock_actual = float(stock_anterior) - float(cantidad)
                    stock_nuevo = producto.stock_actual

                    movimientos.append(
                        {
                            "requisicion": req.numero,
                            "sku": producto.sku,
                            "nombre": producto.nombre[:40],
                            "cantidad": cantidad,
                            "anterior": float(stock_anterior),
                            "nuevo": float(stock_nuevo),
                        }
                    )

                    print(
                        f"  {producto.sku:<12} | {producto.nombre[:35]:<35} | Qty: {cantidad:<6} | {float(stock_anterior):>8.2f} -> {float(stock_nuevo):>8.2f}"
                    )

        # Guardar cambios
        try:
            db.session.commit()

            print("\n" + "=" * 80)
            print(f"[OK] CAMBIOS GUARDADOS")
            print(f"     Total movimientos: {len(movimientos)}")
            print("=" * 80 + "\n")

            # Resumen
            print("RESUMEN DE MOVIMIENTOS:")
            print("-" * 80)
            for mov in movimientos:
                print(
                    f"{mov['requisicion']:<18} | {mov['sku']:<12} | Qty: {mov['cantidad']:<6} | Stock: {mov['anterior']:>8.2f} -> {mov['nuevo']:>8.2f}"
                )

            return True
        except Exception as e:
            db.session.rollback()
            print(f"\n[ERROR] No se pudieron guardar los cambios: {str(e)}")
            return False


if __name__ == "__main__":
    procesar_requisiciones_070126()
