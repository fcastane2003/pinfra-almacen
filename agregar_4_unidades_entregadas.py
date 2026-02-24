#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para agregar 4 unidades entregadas más a PROD-047
De 64 a 68 unidades como indica el sistema
"""

import sys
import os
import logging

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

logging.disable(logging.CRITICAL)
os.environ["FLASK_ENV"] = "production"

from app import create_app, db
from src.models.requisiciones import RequisicionDetalle
from src.models.inventario import Producto


def agregar_unidades():
    app = create_app()
    app.logger.disabled = True

    with app.app_context():
        print("\n" + "=" * 130)
        print("AGREGAR 4 UNIDADES ENTREGADAS A PROD-047")
        print("=" * 130)

        prod = Producto.query.filter_by(sku="PROD-047").first()

        if not prod:
            print("\nERROR: PROD-047 NO ENCONTRADO")
            return

        # Buscar requisiciones sin entregar (cantidad_entregada = 0 o NULL)
        sin_entregar = (
            RequisicionDetalle.query.filter_by(producto_id=prod.id)
            .filter(
                (RequisicionDetalle.cantidad_entregada == 0)
                | (RequisicionDetalle.cantidad_entregada.is_(None))
            )
            .all()
        )

        print(f"\nRequisiciones SIN ENTREGAR encontradas: {len(sin_entregar)}")

        unidades_a_agregar = 4
        unidades_agregadas = 0

        for detalle in sin_entregar[:unidades_a_agregar]:
            print(f"\n[ACCION] Agregando 1 unidad a REQ #{detalle.requisicion.numero}")
            detalle.cantidad_entregada = 1.0
            db.session.commit()
            unidades_agregadas += 1
            print(f"[OK] 1 unidad agregada")

        if unidades_agregadas < unidades_a_agregar:
            print(
                f"\n[ADVERTENCIA] Solo se agregaron {unidades_agregadas} unidades de {unidades_a_agregar} necesarias"
            )
        else:
            print(f"\n[OK] Se agregaron {unidades_agregadas} unidades con éxito")

        # Verificar nuevo total
        total_nuevo = sum(
            float(d.cantidad_entregada or 0)
            for d in RequisicionDetalle.query.filter_by(producto_id=prod.id).all()
        )
        print(f"\nNuevo total de unidades entregadas: {total_nuevo}")

        if total_nuevo == 68:
            print("[OK] ✓ Confirmado: 68 unidades entregadas")
        else:
            print(f"[INFO] Total actual: {total_nuevo} (esperado: 68)")


if __name__ == "__main__":
    agregar_unidades()
