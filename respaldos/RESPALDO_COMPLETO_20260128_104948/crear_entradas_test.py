#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))

from app import app
from src.models import db, MovimientoInventario, Producto, Usuario
from datetime import datetime


def crear_entradas_test():
    """Crear entradas de prueba con observaciones completas"""
    with app.app_context():
        print("\n[CREANDO] Generando ENTRADAS de prueba con observaciones completas...")
        print("-" * 80)

        # Datos de ejemplo: IDs de productos y cantidades
        productos_datos = [
            (104, 1),
            (103, 5),
            (102, 2),
            (101, 2),
            (100, 2),
            (97, 9),
            (96, 30),
            (95, 8),
            (94, 2),
            (93, 5),
            (92, 4),
            (91, 9),
            (90, 25),
            (89, 25),
            (88, 14),
            (87, 6),
            (85, 2),
            (81, 20),
            (79, 40),
            (78, 13),
        ]

        fecha_base = datetime(2026, 1, 11, 20, 34)
        usuario = db.session.query(Usuario).filter_by(username="admin").first()

        if not usuario:
            print("[ERROR] No se encontró usuario admin")
            return

        # Verificar que los productos existan
        creados = 0
        skipped = 0

        for prod_id, cantidad in productos_datos:
            producto = db.session.query(Producto).filter_by(id=prod_id).first()
            if not producto:
                print(f"  [SKIP] Producto {prod_id} no existe")
                skipped += 1
                continue

            # Crear movimiento ENTRADA
            entrada = MovimientoInventario(
                tipo="ENTRADA",
                producto_id=prod_id,
                cantidad=cantidad,
                costo_unitario=producto.costo_unitario,
                observaciones="Compra a Proveedor",  # YA CON OBSERVACION
                fecha=fecha_base,
                usuario_id=usuario.id,
                referencia_tipo="compra",
                referencia_id=None,
            )

            db.session.add(entrada)
            creados += 1

            if creados % 5 == 0:
                print(f"  Creadas: {creados} ENTRADAS...")

        # Guardar todos
        try:
            db.session.commit()
            print(f"\n[OK] CREADAS: {creados} ENTRADAS con observaciones completadas")
            print(f"[SKIP] {skipped} productos no encontrados")
            print("=" * 80)
        except Exception as e:
            db.session.rollback()
            print(f"\n[ERROR] Fallo al crear ENTRADAS: {e}")
            return False

        return True


if __name__ == "__main__":
    crear_entradas_test()
