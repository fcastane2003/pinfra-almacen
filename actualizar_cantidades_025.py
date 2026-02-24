#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Corregir cantidades entregadas en REQ-230126-025
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

os.environ["FLASK_ENV"] = "production"

from app import app, db
from src.models.requisiciones import Requisicion

with app.app_context():
    req = Requisicion.query.filter_by(numero="REQ-230126-025").first()

    if not req:
        print("[ERROR] Requisición no encontrada")
        sys.exit(1)

    print("\n" + "=" * 100)
    print("ACTUALIZANDO CANTIDADES ENTREGADAS - REQ-230126-025")
    print("=" * 100 + "\n")

    # Actualizar las cantidades entregadas para todos los detalles
    for detalle in req.detalles:
        cantidad_solicitada = float(detalle.cantidad_solicitada or 0)
        print(f"[ACTUALIZADO] {detalle.producto.nombre}")
        print(f"  Cantidad Solicitada: {cantidad_solicitada}")
        print(f"  Cantidad Entregada Anterior: {detalle.cantidad_entregada}")

        # Establecer cantidad entregada igual a solicitada
        detalle.cantidad_entregada = cantidad_solicitada

        print(f"  Cantidad Entregada Nueva: {detalle.cantidad_entregada}\n")

    # Guardar cambios
    db.session.commit()

    print("=" * 100)
    print("[OK] Todas las cantidades han sido actualizadas correctamente")
    print("=" * 100 + "\n")
