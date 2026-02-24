#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Marcar REQ-230126-035 y REQ-230126-039 como ENTREGADAS
Simular la entrega de PROD-068 (Pino del Bosque) sin stock
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

os.environ["FLASK_ENV"] = "production"

from app import app, db
from src.models.requisiciones import Requisicion
from src.models.inventario import Producto

requisiciones_a_entregar = ["REQ-230126-035", "REQ-230126-039"]

with app.app_context():
    print("\n" + "=" * 120)
    print("MARCA REQUISICIONES COMO ENTREGADAS Y DESCUENTA INVENTARIO")
    print("=" * 120 + "\n")

    # Obtener el producto a verificar
    prod_068 = Producto.query.filter_by(sku="PROD-068").first()

    if prod_068:
        print(f"[PRODUCTO] {prod_068.sku} - {prod_068.nombre}")
        print(f"  Stock Actual ANTES: {prod_068.stock_actual}\n")

    for numero_req in requisiciones_a_entregar:
        req = Requisicion.query.filter_by(numero=numero_req).first()

        if not req:
            print(f"[ERROR] {numero_req} no encontrada")
            continue

        print(f"[PROCESANDO] {numero_req}")
        print(f"  Solicitante: {req.solicitante.nombre if req.solicitante else 'N/A'}")
        print(f"  Estado Anterior: '{req.estado}'")

        # Marcar como ENTREGADA
        req.estado = "Entregada"

        # Actualizar cantidades entregadas
        for detalle in req.detalles:
            cantidad_solicitada = float(detalle.cantidad_solicitada or 0)
            detalle.cantidad_entregada = cantidad_solicitada

            # Descontar del inventario del producto
            if detalle.producto:
                stock_anterior = float(detalle.producto.stock_actual or 0)
                detalle.producto.stock_actual = stock_anterior - cantidad_solicitada

                print(
                    f"    - {detalle.producto.nombre}: {stock_anterior} -> {detalle.producto.stock_actual}"
                )

        print(f"  Estado Nuevo: '{req.estado}'")
        print()

    # Guardar cambios
    db.session.commit()

    # Verificar stock final
    if prod_068:
        print("\n" + "-" * 120)
        print(f"[RESULTADO] {prod_068.sku} - {prod_068.nombre}")
        print(f"  Stock Actual DESPUES: {prod_068.stock_actual}")

        if float(prod_068.stock_actual) < 0:
            print(
                f"  [!] ALERTA: Stock NEGATIVO - Hay una discrepancia de {abs(float(prod_068.stock_actual))} unidades"
            )
        print()

    print("=" * 120)
    print("[OK] Requisiciones marcadas como ENTREGADAS")
    print("[OK] Inventario actualizado")
    print("=" * 120 + "\n")
