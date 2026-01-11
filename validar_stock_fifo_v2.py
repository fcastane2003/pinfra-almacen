#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
FASE 1.1: VALIDACIÓN DE STOCK VS FIFO
Versión simplificada sin logs de SQLAlchemy
"""

import json
import logging
from datetime import datetime
from app import app, db
from src.models import Producto
from src.models.trazabilidad_fifo import TrazabilidadLotesFifo

# Desactivar logs de SQLAlchemy
logging.getLogger("sqlalchemy").setLevel(logging.CRITICAL)


def validar_stock_fifo():
    """Valida que stock_actual = sum(cantidad_disponible de lotes activos)"""
    with app.app_context():
        print("\n" + "=" * 80)
        print("VALIDACION STOCK ACTUAL vs LOTES FIFO")
        print("=" * 80)
        print(f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

        # Obtener todos los productos
        productos = Producto.query.all()
        print(f"Total de productos: {len(productos)}\n")

        discrepancias = []
        correctos = []
        productos_sin_lotes = []

        # Validación por producto
        for i, producto in enumerate(productos):
            if i % 20 == 0:
                print(f"  Procesando producto {i+1}/{len(productos)}...", end="\r")

            stock_actual = producto.stock_actual or 0

            # Sum de cantidad_disponible en lotes FIFO activos/disponibles
            lotes_producto = TrazabilidadLotesFifo.query.filter_by(
                producto_id=producto.id, estado="Disponible"
            ).all()
            if not lotes_producto:
                # Intentar con 'activo' como respaldo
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

        print("\n" + "=" * 80)
        print("RESUMEN:")
        print("=" * 80)
        print(f"OK PRODUCTOS CORRECTOS: {len(correctos)}")
        print(f"ERROR PRODUCTOS CON DISCREPANCIA: {len(discrepancias)}")
        print(f"WARN PRODUCTOS SIN LOTES: {len(productos_sin_lotes)}")
        print(f"TOTAL VALIDADO: {len(correctos) + len(discrepancias)}")

        # Estadísticas
        print("\n" + "=" * 80)
        print("ESTADÍSTICAS GLOBALES:")
        print("=" * 80)

        total_stock_productos = sum(p.stock_actual or 0 for p in productos)
        total_lotes_activos = (
            db.session.query(db.func.sum(TrazabilidadLotesFifo.cantidad_disponible))
            .filter(TrazabilidadLotesFifo.estado.in_(["activo", "Disponible"]))
            .scalar()
            or 0
        )
        num_lotes_total = TrazabilidadLotesFifo.query.filter(
            TrazabilidadLotesFifo.estado.in_(["activo", "Disponible"])
        ).count()

        print(f"Total en tabla productos: {total_stock_productos:,} unidades")
        print(f"Total en lotes FIFO: {int(total_lotes_activos):,} unidades")
        print(
            f"Diferencia global: {total_stock_productos - int(total_lotes_activos):,} unidades"
        )
        print(f"Total de lotes activos: {num_lotes_total}")
        print(f"Porcentaje correcto: {(len(correctos) / len(productos) * 100):.2f}%")

        # RESULTADO
        print("\n" + "=" * 80)
        if len(discrepancias) == 0 and len(productos_sin_lotes) == 0:
            print("OK VALIDACION EXITOSA: TODOS LOS STOCKS COINCIDEN")
            resultado = "EXITOSA"
        else:
            print("ERROR VALIDACION FALLIDA: EXISTEN DISCREPANCIAS")
            resultado = "FALLIDA"
        print("=" * 80)

        # Si hay discrepancias, mostrarlas
        if discrepancias:
            print("\nDETALLE DE DISCREPANCIAS:")
            for prod in discrepancias[:5]:  # Primeras 5
                print(f"\n  {prod['nombre']} (SKU: {prod['sku']})")
                print(f"    Stock productos: {prod['stock_actual']}")
                print(f"    Stock en lotes: {prod['stock_en_lotes']}")
                print(f"    Diferencia: {prod['diferencia']}")
            if len(discrepancias) > 5:
                print(
                    f"\n  ... y {len(discrepancias)-5} productos mas con discrepancias"
                )

        # GENERAR REPORTE JSON
        reporte = {
            "timestamp": datetime.now().isoformat(),
            "resultado": resultado,
            "resumen": {
                "total_productos": len(productos),
                "productos_correctos": len(correctos),
                "productos_con_discrepancia": len(discrepancias),
                "productos_sin_lotes": len(productos_sin_lotes),
                "total_stock_productos": float(total_stock_productos),
                "total_stock_lotes": float(total_lotes_activos),
                "diferencia_global": float(
                    total_stock_productos - int(total_lotes_activos)
                ),
                "total_lotes_activos": num_lotes_total,
                "porcentaje_correcto": round(len(correctos) / len(productos) * 100, 2),
            },
            "discrepancias": discrepancias[:10],  # Solo primeras 10
            "productos_sin_lotes": productos_sin_lotes,
        }

        # Guardar reporte
        with open("VALIDACION_STOCK_FIFO.json", "w", encoding="utf-8") as f:
            json.dump(reporte, f, indent=2, ensure_ascii=False)

        print("\nOK Reporte completo guardado en: VALIDACION_STOCK_FIFO.json\n")

        return reporte


if __name__ == "__main__":
    reporte = validar_stock_fifo()

    # Retornar código de salida basado en resultado
    exit(0 if reporte["resultado"] == "EXITOSA" else 1)
