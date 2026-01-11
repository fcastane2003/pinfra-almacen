#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
FASE 1.2: VALIDACIÓN DE COSTO PROMEDIO
Verifica que costo_promedio en productos se calcula correctamente desde facturas
"""

import logging
from datetime import datetime
from decimal import Decimal
from app import app, db
from src.models import Producto
from src.models.compras import Factura, FacturaDetalle

# Desactivar logs de SQLAlchemy
logging.getLogger("sqlalchemy").setLevel(logging.CRITICAL)


def validar_costo_promedio():
    """Valida que costo_promedio = sum(cantidad * precio_unitario) / sum(cantidad)"""
    with app.app_context():
        print("\n" + "=" * 80)
        print("VALIDACION COSTO PROMEDIO")
        print("=" * 80)
        print(f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

        # Obtener todos los productos
        productos = Producto.query.all()
        print(f"Total de productos: {len(productos)}\n")

        discrepancias = []
        correctos = []
        sin_facturas = []

        for i, producto in enumerate(productos):
            if i % 20 == 0:
                print(f"  Procesando producto {i+1}/{len(productos)}...", end="\r")

            costo_promedio_bd = Decimal(str(producto.costo_promedio or 0))

            # Obtener detalles de facturas para este producto
            detalles_factura = FacturaDetalle.query.filter_by(
                producto_id=producto.id
            ).all()

            if not detalles_factura:
                sin_facturas.append(
                    {
                        "id": producto.id,
                        "nombre": producto.nombre,
                        "sku": producto.sku,
                        "costo_promedio": float(costo_promedio_bd),
                    }
                )
                continue

            # Calcular costo promedio desde detalles de facturas
            total_costo = Decimal(0)
            total_cantidad = 0

            for detalle in detalles_factura:
                cant = Decimal(str(detalle.cantidad or 0))
                precio = Decimal(str(detalle.precio_unitario or 0))
                total_costo += cant * precio
                total_cantidad += float(cant)

            if total_cantidad > 0:
                costo_calculado = total_costo / Decimal(str(total_cantidad))
            else:
                costo_calculado = Decimal(0)

            # Comparación (permitir pequeño margen por redondeo)
            diferencia = abs(costo_promedio_bd - costo_calculado)
            margen_tolerancia = Decimal("0.01")  # 1 centavo

            if diferencia <= margen_tolerancia:
                correctos.append(
                    {
                        "id": producto.id,
                        "nombre": producto.nombre,
                        "sku": producto.sku,
                        "costo_bd": float(costo_promedio_bd),
                        "costo_calculado": float(costo_calculado),
                        "diferencia": float(diferencia),
                        "facturas": len(detalles_factura),
                    }
                )
            else:
                discrepancias.append(
                    {
                        "id": producto.id,
                        "nombre": producto.nombre,
                        "sku": producto.sku,
                        "costo_bd": float(costo_promedio_bd),
                        "costo_calculado": float(costo_calculado),
                        "diferencia": float(diferencia),
                        "facturas": len(detalles_factura),
                    }
                )

        print("\n" + "=" * 80)
        print("RESUMEN:")
        print("=" * 80)
        print(f"OK PRODUCTOS CORRECTOS: {len(correctos)}")
        print(f"ERROR PRODUCTOS CON DISCREPANCIA: {len(discrepancias)}")
        print(f"WARN PRODUCTOS SIN FACTURAS: {len(sin_facturas)}")
        print(f"TOTAL VALIDADO: {len(correctos) + len(discrepancias)}")

        # Mostrar discrepancias si existen
        if discrepancias:
            print("\nDETALLE DE DISCREPANCIAS:")
            for prod in discrepancias[:10]:
                print(f"\n  {prod['nombre']} (SKU: {prod['sku']})")
                print(f"    Costo en BD: ${prod['costo_bd']:.2f}")
                print(f"    Costo calculado: ${prod['costo_calculado']:.2f}")
                print(f"    Diferencia: ${prod['diferencia']:.2f}")
                print(f"    Facturas: {prod['facturas']}")
            if len(discrepancias) > 10:
                print(f"\n  ... y {len(discrepancias)-10} productos mas")

        # Estadísticas
        print("\n" + "=" * 80)
        print("ESTADÍSTICAS:")
        print("=" * 80)
        if correctos:
            difs = [p["diferencia"] for p in correctos]
            print(f"Promedio diferencia (correctos): ${sum(difs)/len(difs):.4f}")
            print(f"Máxima diferencia (correctos): ${max(difs):.4f}")

        print(f"Porcentaje correcto: {(len(correctos) / len(productos) * 100):.2f}%")

        # Resultado
        print("\n" + "=" * 80)
        if len(discrepancias) == 0:
            print("OK VALIDACION EXITOSA: TODOS LOS COSTOS SON CORRECTOS")
            resultado = "EXITOSA"
        else:
            print("WARN VALIDACION CON ADVERTENCIAS: HAY DISCREPANCIAS DETECTADAS")
            resultado = "PARCIAL"
        print("=" * 80 + "\n")

        return {
            "resultado": resultado,
            "correctos": len(correctos),
            "discrepancias": len(discrepancias),
            "sin_facturas": len(sin_facturas),
            "total": len(productos),
            "detalles_discrepancias": discrepancias[:5],
        }


if __name__ == "__main__":
    reporte = validar_costo_promedio()
    exit(0 if reporte["resultado"] == "EXITOSA" else 1)
