#!/usr/bin/env python
# -*- coding: utf-8 -*-

import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

from app import app, db
from src.models.inventario import MovimientoInventario, Producto
from src.models.compras import Factura
from sqlalchemy import text


def fill_empty_observaciones():
    with app.app_context():
        print("\n" + "=" * 80)
        print("[PASO 1] Identificando ENTRADAS con observaciones vacias...")
        print("=" * 80)

        entradas_sin_obs = MovimientoInventario.query.filter(
            MovimientoInventario.tipo == "ENTRADA",
            (
                MovimientoInventario.observaciones.is_(None)
                | (MovimientoInventario.observaciones == "")
            ),
        ).all()

        total_sin_obs = len(entradas_sin_obs)
        print(f"\n[OK] Total ENTRADAS sin observaciones: {total_sin_obs}")

        if total_sin_obs == 0:
            print("[OK] No hay ENTRADAS con observaciones vacias.")
            return

        print("\n" + "=" * 80)
        print("[PASO 2] Procesando ENTRADAS y llenando observaciones...")
        print("=" * 80)

        actualizadas = 0
        no_procesadas = 0
        ejemplos_actualizadas = []
        ejemplos_no_procesadas = []

        for entrada in entradas_sin_obs:
            print(f"\n  Procesando ID {entrada.id}...", end=" ")

            if entrada.referencia_tipo == "factura" and entrada.referencia_id:
                try:
                    factura = Factura.query.get(entrada.referencia_id)

                    if factura:
                        fecha_factura = (
                            factura.fecha_factura.strftime("%d/%m/%Y")
                            if factura.fecha_factura
                            else "s/f"
                        )
                        numero_factura = factura.numero_factura or "s/n"
                        proveedor = (
                            factura.proveedor.nombre
                            if factura.proveedor
                            else "Proveedor desconocido"
                        )

                        producto = entrada.producto
                        producto_info = (
                            f"{producto.nombre}" if producto else "Producto desconocido"
                        )

                        observacion = f"Entrada vinculada a Factura {numero_factura} de fecha {fecha_factura} (Proveedor: {proveedor}). Producto: {producto_info}"

                        entrada.observaciones = observacion
                        db.session.add(entrada)

                        actualizadas += 1
                        print("[ACTUALIZADA]")

                        if len(ejemplos_actualizadas) < 3:
                            ejemplos_actualizadas.append(
                                {
                                    "id": entrada.id,
                                    "factura": numero_factura,
                                    "observacion": observacion[:60] + "...",
                                }
                            )
                    else:
                        no_procesadas += 1
                        print("[NO ENCONTRADA]")
                        if len(ejemplos_no_procesadas) < 3:
                            ejemplos_no_procesadas.append(
                                {
                                    "id": entrada.id,
                                    "razon": "Factura no encontrada",
                                    "referencia_id": entrada.referencia_id,
                                }
                            )

                except Exception as e:
                    no_procesadas += 1
                    print(f"[ERROR]")
                    if len(ejemplos_no_procesadas) < 3:
                        ejemplos_no_procesadas.append(
                            {
                                "id": entrada.id,
                                "razon": f"Error: {str(e)[:30]}",
                                "referencia_id": entrada.referencia_id,
                            }
                        )
            else:
                no_procesadas += 1
                print("[SIN FACTURA]")

                if len(ejemplos_no_procesadas) < 3:
                    ejemplos_no_procesadas.append(
                        {
                            "id": entrada.id,
                            "razon": f"Tipo: {entrada.referencia_tipo}, ID: {entrada.referencia_id}",
                            "referencia_tipo": entrada.referencia_tipo,
                        }
                    )

        print("\n" + "=" * 80)
        print(f"[PASO 3] Guardando cambios...")
        print("=" * 80)

        try:
            db.session.commit()
            print(f"\n[OK] Cambios guardados exitosamente")
        except Exception as e:
            db.session.rollback()
            print(f"\n[ERROR] Error al guardar cambios: {str(e)}")
            return

        print("\n" + "=" * 80)
        print("[RESUMEN DE OPERACION]")
        print("=" * 80)
        print(f"\nTotal ENTRADAS procesadas: {total_sin_obs}")
        print(f"  [OK] Actualizadas: {actualizadas}")
        print(f"  [!] No procesadas: {no_procesadas}")

        print("\n[Ejemplos de ENTRADAS ACTUALIZADAS]:")
        for ej in ejemplos_actualizadas:
            print(f"  ID {ej['id']}: Factura {ej['factura']}")
            print(f"    Obs: {ej['observacion']}")

        print("\n[Ejemplos de ENTRADAS NO PROCESADAS]:")
        for ej in ejemplos_no_procesadas:
            print(f"  ID {ej['id']}: {ej['razon']}")

        print("\n" + "=" * 80)
        print("[PASO 4] Verificacion final...")
        print("=" * 80)

        restantes = MovimientoInventario.query.filter(
            MovimientoInventario.tipo == "ENTRADA",
            (
                MovimientoInventario.observaciones.is_(None)
                | (MovimientoInventario.observaciones == "")
            ),
        ).count()

        print(f"\nENTRADAS con observaciones vacias restantes: {restantes}")

        if restantes == 0:
            print("[OK] Todas las ENTRADAS tienen observaciones")
        else:
            print(f"[!] Aun hay {restantes} ENTRADAS sin observaciones")

        print("\n" + "=" * 80)


if __name__ == "__main__":
    fill_empty_observaciones()
