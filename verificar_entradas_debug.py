#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))

from app import app
from src.models import db, MovimientoInventario, Producto


def verificar_entradas_reporte():
    with app.app_context():
        print("\n[DEBUG] Verificando ENTRADAS como se muestran en el reporte...")
        print("=" * 120)

        # Obtener ultimas 10 ENTRADAS
        entradas = (
            db.session.query(MovimientoInventario)
            .filter(MovimientoInventario.tipo == "ENTRADA")
            .order_by(MovimientoInventario.fecha.desc())
            .limit(10)
            .all()
        )

        print(f"\nTotal de ENTRADAS encontradas: {len(entradas)}\n")

        if len(entradas) == 0:
            print("[ALERTA] No se encontraron ENTRADAS en la base de datos!")
            return

        print(
            f"{'ID':<6} {'Fecha':<20} {'Producto':<12} {'Cantidad':<10} {'Observaciones':<40} {'Estado'}"
        )
        print("-" * 120)

        vacias = 0
        for entrada in entradas:
            obs = entrada.observaciones if entrada.observaciones else "[VACIA]"
            prod = entrada.producto_id if entrada.producto_id else "N/A"
            if not entrada.observaciones:
                vacias += 1
                estado = "❌ SIN LLENAR"
            else:
                estado = "✓ OK"
            print(
                f"{entrada.id:<6} {str(entrada.fecha):<20} {str(prod):<12} {str(entrada.cantidad):<10} {obs:<40} {estado}"
            )

        print("\n" + "=" * 120)
        print(f"\nENTRADAS sin observaciones: {vacias}")
        print(f"ENTRADAS con observaciones: {len(entradas) - vacias}")
        print(f"Total mostrado: {len(entradas)}")


if __name__ == "__main__":
    verificar_entradas_reporte()
