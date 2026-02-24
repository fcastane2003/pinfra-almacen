#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))

from app import app
from src.models import db, MovimientoInventario


def verificar_observaciones_muestra():
    with app.app_context():
        print("\n[VERIFICACION] Consultando muestra de observaciones en el reporte...")
        print("=" * 100)

        # Obtener 5 SALIDAS con observaciones (muestra del reporte)
        salidas = (
            db.session.query(MovimientoInventario)
            .filter(MovimientoInventario.tipo == "SALIDA")
            .order_by(MovimientoInventario.fecha.desc())
            .limit(5)
            .all()
        )

        print(f"\n[MUESTRA] Ultimas 5 SALIDAS del reporte:\n")
        print(f"{'ID':<6} {'Producto':<12} {'Cantidad':<10} {'Observaciones':<40}")
        print("-" * 100)

        for salida in salidas:
            obs = salida.observaciones if salida.observaciones else "-"
            print(
                f"{salida.id:<6} {str(salida.producto_id):<12} {str(salida.cantidad):<10} {obs:<40}"
            )

        print("\n" + "=" * 100)

        # Verificar si hay alguna SALIDA sin observaciones aun
        sin_obs = (
            db.session.query(MovimientoInventario)
            .filter(
                MovimientoInventario.tipo == "SALIDA",
                (
                    MovimientoInventario.observaciones.is_(None)
                    | (MovimientoInventario.observaciones == "")
                ),
            )
            .count()
        )

        if sin_obs == 0:
            print("\n[EXCELENTE] TODAS las SALIDAS tienen observaciones completadas!")
            print("El reporte mostará datos completos sin campos vacios.")
        else:
            print(f"\n[ADVERTENCIA] Aun hay {sin_obs} SALIDAS sin observaciones")

        print("=" * 100 + "\n")


if __name__ == "__main__":
    verificar_observaciones_muestra()
