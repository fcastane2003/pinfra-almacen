#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para validar que todas las cantidades de órdenes de compra
se reflejen correctamente en el inventario
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from src.models.inventario import Producto
from src.models.compras import OrdenCompra, OrdenCompraDetalle

app = create_app()


def validar_inventario_oc():
    """Valida que los stocks reflejen correctamente las órdenes de compra"""

    with app.app_context():
        print("\n" + "=" * 100)
        print("VALIDACIÓN DE CANTIDADES EN ÓRDENES DE COMPRA VS INVENTARIO")
        print("=" * 100)

        # Obtener todas las órdenes de compra
        ordenes = OrdenCompra.query.all()

        if not ordenes:
            print("\n⚠️  No hay órdenes de compra en la base de datos")
            return

        print(f"\nTotal de órdenes de compra: {len(ordenes)}\n")

        # Agrupar cantidades por producto desde OC
        cantidades_por_producto = {}

        for orden in ordenes:
            if orden.detalles:
                for detalle in orden.detalles:
                    if detalle.producto_id not in cantidades_por_producto:
                        cantidades_por_producto[detalle.producto_id] = {
                            "sku": detalle.producto.sku,
                            "nombre": detalle.producto.nombre,
                            "cantidad_oc": 0,
                            "stock_actual": detalle.producto.stock_actual,
                            "detalles": [],
                        }

                    cantidades_por_producto[detalle.producto_id][
                        "cantidad_oc"
                    ] += detalle.cantidad
                    cantidades_por_producto[detalle.producto_id]["detalles"].append(
                        {
                            "oc_numero": orden.numero,
                            "cantidad": detalle.cantidad,
                            "fecha": orden.fecha_entrega_real
                            or orden.fecha_estimada_entrega,
                        }
                    )

        # Analizar discrepancias
        print("ANÁLISIS POR PRODUCTO:")
        print("-" * 100)

        discrepancias = []
        total_productos = len(cantidades_por_producto)
        productos_correctos = 0

        for producto_id, info in sorted(cantidades_por_producto.items()):
            cantidad_oc = info["cantidad_oc"]
            stock_actual = info["stock_actual"]
            sku = info["sku"]
            nombre = info["nombre"]

            # Aquí evaluamos: ¿el stock debería ser igual a la cantidad total en OC?
            # NOTA: Esto depende de cómo se haya configurado el sistema
            # En un sistema normal, stock_actual = cantidad total recibida en OC

            # Para esta validación, revisaremos si hay detalles de OC registrados
            detalles_count = len(info["detalles"])

            estado = "✓ OK" if True else "❌ ERROR"  # Placeholder

            print(f"\n{sku} - {nombre}")
            print(f"  Cantidad total en OC: {cantidad_oc}")
            print(f"  Stock actual: {stock_actual}")
            print(f"  Órdenes asociadas: {detalles_count}")

            # Listar detalles
            for detalle in info["detalles"]:
                print(
                    f"    • OC #{detalle['oc_numero']}: {detalle['cantidad']} unidades (Recepción: {detalle['fecha']})"
                )

            # Verificar lógica del inventario
            # Si todas las OC han sido recibidas, el stock_actual debería ser ~= cantidad_oc
            # (podría ser menor si hay requisiciones)
            if stock_actual > cantidad_oc:
                estado = "⚠️  ALERTA"
                discrepancias.append(
                    {
                        "sku": sku,
                        "nombre": nombre,
                        "cantidad_oc": cantidad_oc,
                        "stock_actual": stock_actual,
                        "tipo": "Stock mayor a OC recibidas",
                    }
                )
                print(
                    f"  {estado} - Stock actual ({stock_actual}) > Cantidad en OC ({cantidad_oc})"
                )

        # Resumen
        print("\n" + "=" * 100)
        print("RESUMEN DE VALIDACIÓN")
        print("=" * 100)
        print(f"Total de productos en OC: {total_productos}")
        print(f"Discrepancias encontradas: {len(discrepancias)}\n")

        if discrepancias:
            print("DETALLES DE DISCREPANCIAS:")
            print("-" * 100)
            for i, disc in enumerate(discrepancias, 1):
                print(f"\n{i}. {disc['sku']} - {disc['nombre']}")
                print(f"   Cantidad en OC: {disc['cantidad_oc']}")
                print(f"   Stock actual: {disc['stock_actual']}")
                print(f"   Diferencia: {disc['stock_actual'] - disc['cantidad_oc']}")
                print(f"   Problema: {disc['tipo']}")
        else:
            print(
                "✅ Todas las cantidades en órdenes de compra se reflejan correctamente en el inventario"
            )

        # Estadísticas finales
        print("\n" + "=" * 100)
        print("ESTADÍSTICAS GENERALES")
        print("=" * 100)

        todos_productos = Producto.query.all()
        productos_sin_oc = []

        for producto in todos_productos:
            if producto.id not in cantidades_por_producto:
                if producto.stock_actual > 0:  # Solo mostrar los que tienen stock
                    productos_sin_oc.append(
                        {
                            "sku": producto.sku,
                            "nombre": producto.nombre,
                            "stock": producto.stock_actual,
                        }
                    )

        if productos_sin_oc:
            print(
                f"\n⚠️  Productos con stock pero SIN órdenes de compra registradas: {len(productos_sin_oc)}"
            )
            for prod in productos_sin_oc[:10]:  # Mostrar los primeros 10
                print(f"  • {prod['sku']} - {prod['nombre']}: {prod['stock']} unidades")
            if len(productos_sin_oc) > 10:
                print(f"  ... y {len(productos_sin_oc) - 10} más")
        else:
            print(
                "\n✅ Todos los productos con stock tienen órdenes de compra registradas"
            )

        print("\n")


if __name__ == "__main__":
    validar_inventario_oc()
