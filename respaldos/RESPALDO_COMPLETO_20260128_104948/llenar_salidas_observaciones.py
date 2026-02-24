#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))

from app import app
from src.models import db, MovimientoInventario, Requisicion


def llenar_salidas_observaciones():
    with app.app_context():
        print("\n[PROCESANDO] Completando observaciones en SALIDAS...")
        print("-" * 80)

        # Obtener todas las SALIDAS sin observaciones
        salidas_vacias = (
            db.session.query(MovimientoInventario)
            .filter(
                MovimientoInventario.tipo == "SALIDA",
                (
                    MovimientoInventario.observaciones.is_(None)
                    | (MovimientoInventario.observaciones == "")
                ),
            )
            .all()
        )

        print(f"Total de SALIDAS sin observaciones: {len(salidas_vacias)}")

        if len(salidas_vacias) == 0:
            print("[OK] No hay SALIDAS sin observaciones que completar")
            return

        cambios = 0

        for salida in salidas_vacias:
            # Construir observación basada en la referencia
            if salida.referencia_tipo == "requisicion" and salida.referencia_id:
                # Buscar el número de requisición
                try:
                    requisicion = (
                        db.session.query(Requisicion)
                        .filter(Requisicion.id == salida.referencia_id)
                        .first()
                    )

                    if requisicion:
                        nueva_obs = f"Salida por Requisicion {requisicion.numero}"
                    else:
                        nueva_obs = "Salida de Inventario"
                except Exception as ex:
                    print(f"[WARN] Error consultando requisicion: {ex}")
                    nueva_obs = "Salida de Inventario"
            else:
                # Valor por defecto
                nueva_obs = "Salida de Inventario"

            # Actualizar observación
            salida.observaciones = nueva_obs
            cambios += 1

            if cambios % 10 == 0:
                print(f"  Procesados: {cambios}/{len(salidas_vacias)}")

        # Guardar cambios
        try:
            db.session.commit()
            print(
                f"\n[OK] ACTUALIZADO: {cambios} SALIDAS completadas con observaciones"
            )
            print("=" * 80)
        except Exception as e:
            db.session.rollback()
            print(f"\n[ERROR] Fallo al guardar: {e}")
            return False

        return True


if __name__ == "__main__":
    llenar_salidas_observaciones()
