#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))

from app import app
from src.models import db, MovimientoInventario
from sqlalchemy import func


def verificar_estado():
    """Verificar estado completo de observaciones en TODA la BD"""
    with app.app_context():
        print("\n" + "=" * 80)
        print("VERIFICACIÓN FINAL DE OBSERVACIONES")
        print("=" * 80)

        # Por tipo
        for tipo in ["ENTRADA", "SALIDA", "AJUSTE"]:
            total = (
                db.session.query(func.count(MovimientoInventario.id))
                .filter_by(tipo=tipo)
                .scalar()
            )
            con_obs = (
                db.session.query(func.count(MovimientoInventario.id))
                .filter(
                    MovimientoInventario.tipo == tipo,
                    MovimientoInventario.observaciones.isnot(None),
                    MovimientoInventario.observaciones != "",
                )
                .scalar()
            )

            porcentaje = (con_obs / total * 100) if total > 0 else 0
            estado = "✅" if con_obs == total else "❌"
            print(
                f"{estado} {tipo:10} | Total: {total:3d} | Con Observaciones: {con_obs:3d} ({porcentaje:.0f}%)"
            )

        # Total general
        total_general = db.session.query(func.count(MovimientoInventario.id)).scalar()
        con_obs_general = (
            db.session.query(func.count(MovimientoInventario.id))
            .filter(
                MovimientoInventario.observaciones.isnot(None),
                MovimientoInventario.observaciones != "",
            )
            .scalar()
        )

        print("-" * 80)
        if con_obs_general == total_general:
            print(f"✅ TODOS los campos de Observaciones estan COMPLETOS!")
            print(f"   Total: {total_general} registros")
        else:
            print(
                f"❌ FALTAN observaciones en {total_general - con_obs_general} registros"
            )

        print("=" * 80 + "\n")


if __name__ == "__main__":
    verificar_estado()
