#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))

from app import app
from src.models import db, MovimientoInventario


def llenar_entradas_observaciones():
    with app.app_context():
        print("\n[PROCESANDO] Completando observaciones en ENTRADAS...")
        print("-" * 80)

        # Obtener todas las ENTRADAS sin observaciones
        entradas_vacias = (
            db.session.query(MovimientoInventario)
            .filter(
                MovimientoInventario.tipo == "ENTRADA",
                (
                    MovimientoInventario.observaciones.is_(None)
                    | (MovimientoInventario.observaciones == "")
                ),
            )
            .all()
        )

        print(f"Total de ENTRADAS sin observaciones: {len(entradas_vacias)}")

        if len(entradas_vacias) == 0:
            print("[OK] No hay ENTRADAS sin observaciones que completar")
            return

        cambios = 0

        for entrada in entradas_vacias:
            # Construir observación estandar para ENTRADAS
            nueva_obs = "Compra a Proveedor"

            # Actualizar observación
            entrada.observaciones = nueva_obs
            cambios += 1

            if cambios % 50 == 0:
                print(f"  Procesadas: {cambios}/{len(entradas_vacias)}")

        # Guardar cambios
        try:
            db.session.commit()
            print(
                f"\n[OK] ACTUALIZADO: {cambios} ENTRADAS completadas con observaciones"
            )
            print("=" * 80)
        except Exception as e:
            db.session.rollback()
            print(f"\n[ERROR] Fallo al guardar: {e}")
            return False

        return True


if __name__ == "__main__":
    llenar_entradas_observaciones()
