#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys
import os

# Agregar ruta y configurar encoding
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))

from app import app
from src.models import db, MovimientoInventario


def auditar_observaciones():
    with app.app_context():
        print(
            "\n[AUDITORIA] Analizando observaciones vacias en todos los movimientos..."
        )
        print("-" * 80)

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

        print(f"\nENTRADAS:")
        print(f"  Total: {total_entradas}")
        print(f"  Sin observaciones: {entradas_vacias}")
        print(f"  Con observaciones: {total_entradas - entradas_vacias}")

        print(f"\nSALIDAS:")
        print(f"  Total: {total_salidas}")
        print(f"  Sin observaciones: {salidas_vacias}")
        print(f"  Con observaciones: {total_salidas - salidas_vacias}")

        print(f"\nAJUSTES:")
        print(f"  Total: {total_ajustes}")
        print(f"  Sin observaciones: {ajustes_vacios}")
        print(f"  Con observaciones: {total_ajustes - ajustes_vacios}")

        print("\n" + "-" * 80)
        total_vacios = entradas_vacias + salidas_vacias + ajustes_vacios
        print(
            f"TOTAL sin observaciones: {total_vacios} de {total_entradas + total_salidas + total_ajustes}"
        )

        # Mostrar ejemplos si existen vacios
        if entradas_vacias > 0:
            print(f"\n[EJEMPLOS] ENTRADAS sin observaciones (primeros 5):")
            entradas = (
                db.session.query(MovimientoInventario)
                .filter(
                    MovimientoInventario.tipo == "ENTRADA",
                    (
                        MovimientoInventario.observaciones.is_(None)
                        | (MovimientoInventario.observaciones == "")
                    ),
                )
                .limit(5)
                .all()
            )
            for e in entradas:
                print(
                    f"  ID: {e.id}, Producto: {e.producto_id}, Cantidad: {e.cantidad}, Fecha: {e.fecha}"
                )

        if salidas_vacias > 0:
            print(f"\n[EJEMPLOS] SALIDAS sin observaciones (primeros 5):")
            salidas = (
                db.session.query(MovimientoInventario)
                .filter(
                    MovimientoInventario.tipo == "SALIDA",
                    (
                        MovimientoInventario.observaciones.is_(None)
                        | (MovimientoInventario.observaciones == "")
                    ),
                )
                .limit(5)
                .all()
            )
            for s in salidas:
                print(
                    f"  ID: {s.id}, Producto: {s.producto_id}, Cantidad: {s.cantidad}, Fecha: {s.fecha}"
                )

        if ajustes_vacios > 0:
            print(f"\n[EJEMPLOS] AJUSTES sin observaciones (primeros 5):")
            ajustes = (
                db.session.query(MovimientoInventario)
                .filter(
                    MovimientoInventario.tipo == "AJUSTE",
                    (
                        MovimientoInventario.observaciones.is_(None)
                        | (MovimientoInventario.observaciones == "")
                    ),
                )
                .limit(5)
                .all()
            )
            for a in ajustes:
                print(
                    f"  ID: {a.id}, Producto: {a.producto_id}, Cantidad: {a.cantidad}, Fecha: {a.fecha}"
                )

        print("\n" + "=" * 80)


if __name__ == "__main__":
    auditar_observaciones()
