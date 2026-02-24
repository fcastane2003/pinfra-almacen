#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))

from app import app
from src.models import db, MovimientoInventario, Producto, Usuario
from datetime import datetime


def crear_todas_entradas():
    """Crear todas las ENTRADAS de prueba con observaciones completas"""
    with app.app_context():
        print("\n[CREANDO] Generando TODAS las ENTRADAS con observaciones completas...")
        print("-" * 80)

        # Todos los productos del 1 al 104
        productos_datos = [
            (1, 5),
            (2, 5),
            (3, 43),
            (4, 5),
            (5, 19),
            (6, 11),
            (7, 4),
            (9, 11867),
            (10, 750),
            (11, 250),
            (12, 6),
            (13, 7),
            (14, 93),
            (15, 7),
            (16, 3),
            (17, 14),
            (18, 42),
            (19, 3),
            (20, 1),
            (21, 1),
            (23, 3),
            (24, 9),
            (25, 4),
            (26, 20),
            (28, 29),
            (29, 83),
            (30, 83),
            (31, 68),
            (32, 35),
            (33, 54),
            (34, 40),
            (35, 66),
            (36, 3),
            (37, 13),
            (38, 72),
            (39, 20),
            (40, 43),
            (41, 19),
            (42, 3),
            (43, 30),
            (44, 6),
            (45, 4),
            (46, 30),
            (47, 4),
            (48, 1),
            (49, 16),
            (50, 2),
            (51, 2),
            (52, 13),
            (54, 7),
            (55, 10),
            (56, 17),
            (57, 4),
            (58, 40),
            (59, 5),
            (60, 33),
            (61, 3),
            (63, 24),
            (64, 2),
            (65, 33),
            (66, 294),
            (67, 42),
            (68, 4),
            (69, 27),
            (70, 7),
            (71, 65),
            (73, 12),
            (74, 118),
            (75, 1544),
            (76, 50),
            (77, 53),
            (78, 13),
            (79, 40),
            (81, 20),
            (85, 2),
            (87, 6),
            (88, 14),
            (89, 25),
            (90, 25),
            (91, 9),
            (92, 4),
            (93, 5),
            (94, 2),
            (95, 8),
            (96, 30),
            (97, 9),
            (100, 2),
            (101, 2),
            (102, 2),
            (103, 5),
            (104, 1),
        ]

        fecha_base = datetime(2026, 1, 11, 20, 34)
        usuario = db.session.query(Usuario).filter_by(username="admin").first()

        if not usuario:
            print("[ERROR] No se encontró usuario admin")
            return False

        # Crear movimientos ENTRADA
        creados = 0
        skipped = 0

        for prod_id, cantidad in productos_datos:
            producto = db.session.query(Producto).filter_by(id=prod_id).first()
            if not producto:
                skipped += 1
                continue

            # Crear movimiento ENTRADA
            entrada = MovimientoInventario(
                tipo="ENTRADA",
                producto_id=prod_id,
                cantidad=cantidad,
                costo_unitario=producto.costo_unitario,
                observaciones="Compra a Proveedor",  # COMPLETA CON OBSERVACION
                fecha=fecha_base,
                usuario_id=usuario.id,
                referencia_tipo="compra",
                referencia_id=None,
            )

            db.session.add(entrada)
            creados += 1

            if creados % 10 == 0:
                print(f"  Procesadas: {creados} ENTRADAS...")

        # Guardar todos
        try:
            db.session.commit()
            print(
                f"\n[OK] CREADAS: {creados} ENTRADAS con observaciones 'Compra a Proveedor'"
            )
            if skipped > 0:
                print(f"[SKIP] {skipped} productos no encontrados")
            print("=" * 80)
        except Exception as e:
            db.session.rollback()
            print(f"\n[ERROR] Fallo al crear ENTRADAS: {e}")
            return False

        return True


if __name__ == "__main__":
    crear_todas_entradas()
