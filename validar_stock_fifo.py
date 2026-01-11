#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
FASE 1.1: VALIDACIÓN DE STOCK VS FIFO
Compara stock_actual en productos con sum(cantidad_disponible) en lotes FIFO
Genera reporte detallado de discrepancias
"""

import json
from datetime import datetime
from app import app, db
from src.models import Producto
from src.models.trazabilidad_fifo import TrazabilidadLotesFifo


def validar_stock_fifo():
    """
    Valida que stock_actual = sum(cantidad_disponible de lotes activos)
    """
    with app.app_context():
        print("\n" + "=" * 80)
        print("VALIDACIÓN STOCK ACTUAL vs LOTES FIFO")
        print("=" * 80)
        print(f"Fecha de auditoría: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

        # Obtener todos los productos
        productos = Producto.query.all()
        print(f"Total de productos en base de datos: {len(productos)}\n")

        discrepancias = []
        correctos = []
        productos_sin_lotes = []

        # Validación por producto
        for producto in productos:
            # Stock actual en productos
            stock_actual = producto.stock_actual or 0

            # Sum de cantidad_disponible en lotes FIFO activos
            lotes_producto = TrazabilidadLotesFifo.query.filter_by(
                producto_id=producto.id, estado="activo"
            ).all()

            stock_en_lotes = sum(
                lote.cantidad_disponible
                for lote in lotes_producto
                if lote.cantidad_disponible
            )

            # Comparación
            diferencia = stock_actual - stock_en_lotes

            if diferencia == 0:
                correctos.append(
                    {
                        "id": producto.id,
                        "nombre": producto.nombre,
                        "sku": producto.sku,
                        "stock": stock_actual,
                        "lotes": len(lotes_producto),
                    }
                )
            else:
                discrepancias.append(
                    {
                        "id": producto.id,
                        "nombre": producto.nombre,
                        "sku": producto.sku,
                        "stock_actual": stock_actual,
                        "stock_en_lotes": stock_en_lotes,
                        "diferencia": diferencia,
                        "num_lotes": len(lotes_producto),
                        "lotes_detalle": [
                            {
                                "id": lote.id,
                                "numero": lote.numero_lote,
                                "fecha": str(lote.fecha_ingreso),
                                "cantidad_disponible": lote.cantidad_disponible,
                                "estado": lote.estado,
                            }
                            for lote in lotes_producto
                        ],
                    }
                )

            if stock_actual > 0 and len(lotes_producto) == 0:
                productos_sin_lotes.append(
                    {
                        "id": producto.id,
                        "nombre": producto.nombre,
                        "sku": producto.sku,
                        "stock_actual": stock_actual,
                    }
                )

        # RESUMEN
        print(f"OK PRODUCTOS CORRECTOS: {len(correctos)}")
        print(f"ERROR PRODUCTOS CON DISCREPANCIA: {len(discrepancias)}")
        print(f"WARN PRODUCTOS SIN LOTES: {len(productos_sin_lotes)}")
        print(f"INFO TOTAL VALIDADO: {len(correctos) + len(discrepancias)}")

        # DETALLE DE CORRECTOS
        if correctos:
            print("\n" + "-" * 80)
            print("PRODUCTOS CON STOCK CORRECTO:")
            print("-" * 80)
            for prod in correctos[:10]:  # Mostrar primeros 10
                print(
                    f"  OK {prod['nombre']:<40} | Stock: {prod['stock']:>8} | Lotes: {prod['lotes']}"
                )
            if len(correctos) > 10:
                print(f"  ... y {len(correctos) - 10} mas")

        # DETALLE DE DISCREPANCIAS (CRÍTICO)
        if discrepancias:
            print("\n" + "-" * 80)
            print("ERROR DISCREPANCIAS ENCONTRADAS (CRITICO):")
            print("-" * 80)
            for prod in discrepancias:
                print(f"\n  Producto: {prod['nombre']} (SKU: {prod['sku']})")
                print(f"    Stock en tabla productos: {prod['stock_actual']}")
                print(f"    Stock en lotes FIFO: {prod['stock_en_lotes']}")
                print(f"    DIFERENCIA: {prod['diferencia']} [WARN]")
                print(f"    Numero de lotes: {prod['num_lotes']}")
                if prod["lotes_detalle"]:
                    print(f"    Detalle de lotes:")
                    for lote in prod["lotes_detalle"]:
                        print(
                            f"      - Lote {lote['numero']}: {lote['cantidad_disponible']} unidades ({lote['estado']})"
                        )

        # DETALLE DE PRODUCTOS SIN LOTES
        if productos_sin_lotes:
            print("\n" + "-" * 80)
            print("WARN PRODUCTOS CON STOCK PERO SIN LOTES FIFO:")
            print("-" * 80)
            for prod in productos_sin_lotes:
                print(
                    f"  WARN {prod['nombre']} (SKU: {prod['sku']}) | Stock: {prod['stock_actual']}"
                )

        # ESTADÍSTICAS GLOBALES
        print("\n" + "=" * 80)
        print("ESTADÍSTICAS GLOBALES:")
        print("=" * 80)

        # Totales
        total_stock_productos = sum(p.stock_actual or 0 for p in productos)
        total_lotes_activos = (
            db.session.query(db.func.sum(TrazabilidadLotesFifo.cantidad_disponible))
            .filter_by(estado="activo")
            .scalar()
            or 0
        )
        num_lotes_total = TrazabilidadLotesFifo.query.filter_by(estado="activo").count()

        print(f"Total de unidades en tabla productos: {total_stock_productos:,}")
        print(f"Total de unidades en lotes FIFO: {total_lotes_activos:,}")
        print(f"Diferencia global: {total_stock_productos - total_lotes_activos:,}")
        print(f"Total de lotes activos: {num_lotes_total}")
        print(
            f"Porcentaje de productos correctos: {(len(correctos) / len(productos) * 100):.2f}%"
        )

        # Resultado final
        print("\n" + "=" * 80)
        if len(discrepancias) == 0 and len(productos_sin_lotes) == 0:
            print("OK VALIDACION EXITOSA: TODOS LOS STOCKS COINCIDEN CON LOTES FIFO")
            resultado = "EXITOSA"
        else:
            print("ERROR VALIDACION FALLIDA: HAY DISCREPANCIAS QUE DEBEN CORREGIRSE")
            resultado = "FALLIDA"
        print("=" * 80 + "\n")

        # GENERAR REPORTE JSON
        reporte = {
            "timestamp": datetime.now().isoformat(),
            "resultado": resultado,
            "resumen": {
                "total_productos": len(productos),
                "productos_correctos": len(correctos),
                "productos_con_discrepancia": len(discrepancias),
                "productos_sin_lotes": len(productos_sin_lotes),
                "total_stock_productos": total_stock_productos,
                "total_stock_lotes": int(total_lotes_activos),
                "diferencia_global": total_stock_productos - int(total_lotes_activos),
                "total_lotes_activos": num_lotes_total,
                "porcentaje_correcto": round(len(correctos) / len(productos) * 100, 2),
            },
            "discrepancias": discrepancias,
            "productos_sin_lotes": productos_sin_lotes,
            "productos_correctos_sample": correctos[
                :20
            ],  # Solo primeros 20 para el JSON
        }

        # Guardar reporte
        with open("VALIDACION_STOCK_FIFO.json", "w", encoding="utf-8") as f:
            json.dump(reporte, f, indent=2, ensure_ascii=False)
        print("OK Reporte guardado en: VALIDACION_STOCK_FIFO.json")

        return reporte


if __name__ == "__main__":
    reporte = validar_stock_fifo()
