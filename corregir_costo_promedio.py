#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
FASE 1.2: CORRECCION AUTOMATICA DE COSTO PROMEDIO
Recalcula y corrige costo_promedio en productos basado en facturas
"""

import logging
import json
from datetime import datetime
from decimal import Decimal
from app import app, db
from src.models import Producto
from src.models.compras import FacturaDetalle

# Desactivar logs de SQLAlchemy
logging.getLogger("sqlalchemy").setLevel(logging.CRITICAL)


def corregir_costo_promedio():
    """Recalcula y corrige costo_promedio de todos los productos"""
    with app.app_context():
        print("\n" + "=" * 80)
        print("CORRECCION AUTOMATICA DE COSTO PROMEDIO")
        print("=" * 80)
        print(f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

        # Obtener todos los productos
        productos = Producto.query.all()
        print(f"Total de productos: {len(productos)}\n")

        cambios = []
        sin_cambios = []
        sin_facturas = []

        for i, producto in enumerate(productos):
            if i % 20 == 0:
                print(f"  Procesando producto {i+1}/{len(productos)}...", end="\r")

            costo_promedio_actual = Decimal(str(producto.costo_promedio or 0))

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
                        "costo_actual": float(costo_promedio_actual),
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

            # Comparacion
            diferencia = abs(costo_promedio_actual - costo_calculado)
            margen_tolerancia = Decimal("0.01")

            if diferencia > margen_tolerancia:
                # Registrar cambio
                cambios.append(
                    {
                        "id": producto.id,
                        "nombre": producto.nombre,
                        "sku": producto.sku,
                        "costo_anterior": float(costo_promedio_actual),
                        "costo_nuevo": float(costo_calculado),
                        "diferencia": float(diferencia),
                        "facturas": len(detalles_factura),
                    }
                )

                # Actualizar en BD
                producto.costo_promedio = costo_calculado
                producto.costo_unitario = costo_calculado
                db.session.add(producto)
            else:
                sin_cambios.append(
                    {
                        "id": producto.id,
                        "nombre": producto.nombre,
                        "sku": producto.sku,
                        "costo": float(costo_promedio_actual),
                    }
                )

        # Confirmar cambios
        print("\n" + "=" * 80)
        print("RESUMEN DE CAMBIOS:")
        print("=" * 80)
        print(f"OK PRODUCTOS CORREGIDOS: {len(cambios)}")
        print(f"OK PRODUCTOS SIN CAMBIOS: {len(sin_cambios)}")
        print(f"WARN PRODUCTOS SIN FACTURAS: {len(sin_facturas)}")
        print(f"TOTAL: {len(cambios) + len(sin_cambios) + len(sin_facturas)}")

        # Mostrar cambios
        if cambios:
            print("\nDETALLE DE CAMBIOS (primeros 10):")
            for i, prod in enumerate(cambios[:10]):
                print(f"\n  {i+1}. {prod['nombre']} (SKU: {prod['sku']})")
                print(f"     Costo anterior: ${prod['costo_anterior']:.2f}")
                print(f"     Costo nuevo: ${prod['costo_nuevo']:.2f}")
                print(f"     Diferencia: ${prod['diferencia']:.2f}")
                print(f"     Facturas: {prod['facturas']}")
            if len(cambios) > 10:
                print(f"\n  ... y {len(cambios)-10} productos mas")

        print("\n" + "=" * 80)
        print("CONFIRMANDO CAMBIOS EN BASE DE DATOS...")
        print("=" * 80)

        try:
            db.session.commit()
            print(f"OK Se han actualizado {len(cambios)} productos correctamente")

            # Guardar reporte
            reporte = {
                "fecha": datetime.now().isoformat(),
                "total_productos": len(productos),
                "productos_corregidos": len(cambios),
                "productos_sin_cambios": len(sin_cambios),
                "productos_sin_facturas": len(sin_facturas),
                "cambios_realizados": cambios[:20],  # Primeros 20 para no saturar JSON
                "total_cambios_completo": len(cambios),
                "resultado": "EXITOSA",
            }

            with open("CORRECCION_COSTO_PROMEDIO.json", "w", encoding="utf-8") as f:
                json.dump(reporte, f, indent=2, ensure_ascii=False)

            print("OK Reporte generado: CORRECCION_COSTO_PROMEDIO.json")

        except Exception as e:
            print(f"ERROR al guardar cambios: {str(e)}")
            db.session.rollback()
            return {"resultado": "ERROR", "error": str(e), "cambios": 0}

        print("\n" + "=" * 80)
        print("OK CORRECCION EXITOSA: TODOS LOS COSTOS ACTUALIZADOS")
        print("=" * 80 + "\n")

        return {
            "resultado": "EXITOSA",
            "cambios": len(cambios),
            "sin_cambios": len(sin_cambios),
            "sin_facturas": len(sin_facturas),
        }


if __name__ == "__main__":
    reporte = corregir_costo_promedio()
    exit(0 if reporte["resultado"] == "EXITOSA" else 1)
