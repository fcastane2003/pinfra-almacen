#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))

from app import app
from src.models import db, MovimientoInventario


def validar_observaciones_completadas():
    with app.app_context():
        print("\n[VALIDACION] Verificando observaciones completadas...")
        print("=" * 80)

        # Contar registros vacios por tipo
        entradas_vacias = (
            db.session.query(MovimientoInventario)
            .filter(
                MovimientoInventario.tipo == "ENTRADA",
                (
                    MovimientoInventario.observaciones.is_(None)
                    | (MovimientoInventario.observaciones == "")
                ),
            )
            .count()
        )

        salidas_vacias = (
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

        ajustes_vacios = (
            db.session.query(MovimientoInventario)
            .filter(
                MovimientoInventario.tipo == "AJUSTE",
                (
                    MovimientoInventario.observaciones.is_(None)
                    | (MovimientoInventario.observaciones == "")
                ),
            )
            .count()
        )

        # Totales por tipo
        total_entradas = (
            db.session.query(MovimientoInventario)
            .filter(MovimientoInventario.tipo == "ENTRADA")
            .count()
        )

        total_salidas = (
            db.session.query(MovimientoInventario)
            .filter(MovimientoInventario.tipo == "SALIDA")
            .count()
        )

        total_ajustes = (
            db.session.query(MovimientoInventario)
            .filter(MovimientoInventario.tipo == "AJUSTE")
            .count()
        )

        print("\nESTADO ACTUAL:")
        print("-" * 80)
        print(f"\nENTRADAS:")
        print(f"  Total: {total_entradas}")
        print(f"  Sin observaciones: {entradas_vacias}")
        print(
            f"  Completitud: {100 * (total_entradas - entradas_vacias) // total_entradas if total_entradas > 0 else 0}%"
        )

        print(f"\nSALIDAS:")
        print(f"  Total: {total_salidas}")
        print(f"  Sin observaciones: {salidas_vacias}")
        print(
            f"  Completitud: {100 * (total_salidas - salidas_vacias) // total_salidas if total_salidas > 0 else 0}%"
        )

        print(f"\nAJUSTES:")
        print(f"  Total: {total_ajustes}")
        print(f"  Sin observaciones: {ajustes_vacios}")
        print(
            f"  Completitud: {100 * (total_ajustes - ajustes_vacios) // total_ajustes if total_ajustes > 0 else 0}%"
        )

        print("\n" + "-" * 80)
        total_vacios = entradas_vacias + salidas_vacias + ajustes_vacios
        total = total_entradas + total_salidas + total_ajustes
        if total > 0:
            porcentaje = 100 * (total - total_vacios) // total
        else:
            porcentaje = 0

        print(
            f"TOTAL de observaciones completadas: {total - total_vacios} de {total} ({porcentaje}%)"
        )
        print(f"TOTAL sin observaciones: {total_vacios}")

        if total_vacios == 0:
            print("\n[EXCELENTE] TODOS los campos de Observaciones estan completos!")
        else:
            print(f"\n[PENDIENTE] Aun hay {total_vacios} campos sin observaciones")

        print("=" * 80)


if __name__ == "__main__":
    validar_observaciones_completadas()
