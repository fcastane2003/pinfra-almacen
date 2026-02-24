#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Script para llenar observaciones vacías en ENTRADAS con información de facturas.

Este script:
1. Identifica ENTRADAS con observaciones NULL o vacías
2. Si tienen referencia a factura, obtiene el número de factura y fecha
3. Genera una observación descriptiva con esa información
4. Actualiza la observación en la base de datos
"""

import os
import sys
from datetime import datetime

# Agregar el directorio del proyecto al path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app, db
from src.models.inventario import MovimientoInventario, Producto
from src.models.compras import Factura
from sqlalchemy import text


def fill_empty_observaciones():
    """Llena observaciones vacías en ENTRADAS con información de facturas."""

    with app.app_context():
        print("\n" + "=" * 80)
        print("[PASO 1] Identificando ENTRADAS con observaciones vacías...")
        print("=" * 80)

        # Obtener ENTRADAS sin observaciones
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
            print("[✓] No hay ENTRADAS con observaciones vacías.")
            return

        # Procesar cada ENTRADA sin observaciones
        print("\n" + "=" * 80)
        print("[PASO 2] Procesando ENTRADAS y llenando observaciones...")
        print("=" * 80)

        actualizadas = 0
        no_procesadas = 0
        ejemplos_actualizadas = []
        ejemplos_no_procesadas = []

        for entrada in entradas_sin_obs:
            print(f"\n  Procesando ID {entrada.id}...", end=" ")

            # Si tiene referencia a factura
            if entrada.referencia_tipo == "factura" and entrada.referencia_id:
                try:
                    factura = Factura.query.get(entrada.referencia_id)

                    if factura:
                        # Construir observación descriptiva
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

                        # Obtener información del producto
                        producto = entrada.producto
                        producto_info = (
                            f"{producto.nombre}" if producto else "Producto desconocido"
                        )

                        observacion = f"Entrada vinculada a Factura {numero_factura} de fecha {fecha_factura} (Proveedor: {proveedor}). Producto: {producto_info}"

                        entrada.observaciones = observacion
                        db.session.add(entrada)

                        actualizadas += 1
                        print(f"✓ ACTUALIZADA")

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
                        print(f"⚠ Factura no encontrada")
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
                    print(f"✗ ERROR: {str(e)[:40]}")
                    if len(ejemplos_no_procesadas) < 3:
                        ejemplos_no_procesadas.append(
                            {
                                "id": entrada.id,
                                "razon": f"Error procesando: {str(e)[:30]}",
                                "referencia_id": entrada.referencia_id,
                            }
                        )
            else:
                # Sin referencia a factura
                no_procesadas += 1
                print(f"⚠ Sin referencia a factura")

                if len(ejemplos_no_procesadas) < 3:
                    ejemplos_no_procesadas.append(
                        {
                            "id": entrada.id,
                            "razon": f"Tipo: {entrada.referencia_tipo}, ID: {entrada.referencia_id}",
                            "referencia_tipo": entrada.referencia_tipo,
                        }
                    )

        # Guardar cambios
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

        # Resumen
        print("\n" + "=" * 80)
        print("[RESUMEN DE OPERACIÓN]")
        print("=" * 80)
        print(f"\nTotal ENTRADAS procesadas: {total_sin_obs}")
        print(f"  ✓ Actualizadas: {actualizadas}")
        print(f"  ⚠ No procesadas: {no_procesadas}")

        print("\n[Ejemplos de ENTRADAS ACTUALIZADAS]:")
        for ej in ejemplos_actualizadas:
            print(f"  ID {ej['id']}: Factura {ej['factura']}")
            print(f"    Obs: {ej['observacion']}")

        print("\n[Ejemplos de ENTRADAS NO PROCESADAS]:")
        for ej in ejemplos_no_procesadas:
            print(f"  ID {ej['id']}: {ej['razon']}")

        # Verificación final
        print("\n" + "=" * 80)
        print("[PASO 4] Verificación final...")
        print("=" * 80)

        restantes = MovimientoInventario.query.filter(
            MovimientoInventario.tipo == "ENTRADA",
            (
                MovimientoInventario.observaciones.is_(None)
                | (MovimientoInventario.observaciones == "")
            ),
        ).count()

        print(f"\nENTRADAS con observaciones vacías restantes: {restantes}")

        if restantes == 0:
            print("✓ [SUCCESS] Todas las ENTRADAS tienen observaciones")
        else:
            print(f"⚠ Aún hay {restantes} ENTRADAS sin observaciones")

        print("\n" + "=" * 80)


if __name__ == "__main__":
    fill_empty_observaciones()
