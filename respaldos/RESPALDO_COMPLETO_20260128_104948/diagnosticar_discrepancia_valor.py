#!/usr/bin/env python3
"""
Script de diagnóstico para encontrar la discrepancia de $25.65 en Valor Total
Entre módulo IA y módulo Inventario
"""

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from src.models import db
from src.models.inventario import Producto
from flask import Flask
from config import config


def analizar_discrepancia():
    """Analiza la discrepancia de $25.65 en Valor Total"""

    # Crear app context
    app = Flask(__name__)
    app.config.from_object(config["development"])
    db.init_app(app)

    with app.app_context():
        print("\n" + "=" * 80)
        print("🔍 ANÁLISIS DE DISCREPANCIA - VALOR TOTAL ALMACÉN")
        print("=" * 80 + "\n")

        # Obtener todos los productos
        productos = Producto.query.all()

        print(f"📊 Total de productos en BD: {len(productos)}\n")

        # Calcular valor total usando método IA (Python loop)
        valor_total_ia = 0
        productos_con_valor = []

        for p in productos:
            stock = float(p.stock_actual or 0)
            costo = float(p.costo_unitario or 0)
            valor = stock * costo

            if valor > 0:
                productos_con_valor.append(
                    {
                        "id": p.id,
                        "nombre": p.nombre,
                        "sku": p.sku,
                        "stock_actual": stock,
                        "costo_unitario": costo,
                        "valor_total": valor,
                        "activo": p.activo,
                    }
                )

            valor_total_ia += valor

        print(f"💰 Valor Total IA (método Python): ${valor_total_ia:,.2f}")
        print(f"💰 Valor Total Inventario (SQL): $79,820.36")
        print(f"📉 Diferencia: ${valor_total_ia - 79820.36:,.2f}\n")

        # Buscar productos inactivos
        print("\n" + "-" * 80)
        print("🔴 PRODUCTOS INACTIVOS CON STOCK:")
        print("-" * 80)

        inactivos_con_stock = []
        for p in productos:
            if not p.activo and (p.stock_actual or 0) > 0:
                valor = float(p.stock_actual or 0) * float(p.costo_unitario or 0)
                inactivos_con_stock.append(
                    {
                        "id": p.id,
                        "nombre": p.nombre,
                        "sku": p.sku,
                        "stock": float(p.stock_actual or 0),
                        "costo": float(p.costo_unitario or 0),
                        "valor": valor,
                    }
                )
                print(
                    f"  ID: {p.id} | {p.nombre:40} | Stock: {float(p.stock_actual or 0):>8} | Costo: ${float(p.costo_unitario or 0):>8.2f} | Valor: ${valor:>12,.2f}"
                )

        if not inactivos_con_stock:
            print("  ✓ No hay productos inactivos con stock")

        total_inactivos = sum(p["valor"] for p in inactivos_con_stock)
        print(f"\n  Total valor inactivos: ${total_inactivos:,.2f}")

        # Buscar productos con costo_unitario = NULL
        print("\n" + "-" * 80)
        print("🟡 PRODUCTOS CON COSTO_UNITARIO = NULL:")
        print("-" * 80)

        productos_sin_costo = []
        for p in productos:
            if p.costo_unitario is None and (p.stock_actual or 0) > 0:
                productos_sin_costo.append(p)
                print(
                    f"  ID: {p.id} | {p.nombre:40} | Stock: {float(p.stock_actual or 0):>8}"
                )

        if not productos_sin_costo:
            print("  ✓ No hay productos sin costo unitario")

        # Buscar exactamente $25.65
        print("\n" + "-" * 80)
        print("🎯 BÚSQUEDA: Productos con valor total = $25.65 (o cercano):")
        print("-" * 80)

        target = 25.65
        tolerance = 0.01
        productos_coincidentes = [
            p for p in productos_con_valor if abs(p["valor_total"] - target) < tolerance
        ]

        if productos_coincidentes:
            for p in productos_coincidentes:
                print(f"\n  ✓ ENCONTRADO:")
                print(f"    ID: {p['id']}")
                print(f"    Nombre: {p['nombre']}")
                print(f"    SKU: {p['sku']}")
                print(f"    Stock Actual: {p['stock_actual']}")
                print(f"    Costo Unitario: ${p['costo_unitario']:.2f}")
                print(f"    Valor Total: ${p['valor_total']:.2f}")
                print(f"    Activo: {'Sí' if p['activo'] else 'No ❌'}")
        else:
            print("  ℹ️  No hay productos con valor exacto de $25.65")
            print(f"\n  Buscando múltiplos o divisores...")

            # Buscar múltiplos de 25.65 que sumen en conjunto
            for multiple in range(1, 5):
                productos_multiples = [
                    p
                    for p in productos_con_valor
                    if abs(p["valor_total"] - (target * multiple)) < tolerance
                ]
                if productos_multiples:
                    print(
                        f"\n  Encontrados {len(productos_multiples)} productos con ${target * multiple:.2f}:"
                    )
                    for p in productos_multiples:
                        print(f"    - {p['nombre']} (${p['valor_total']:.2f})")

        # Productos con valor cercano a 25.65
        print("\n" + "-" * 80)
        print("🔍 PRODUCTOS CON VALOR CERCANO (±$5):")
        print("-" * 80)

        cercanos = [p for p in productos_con_valor if 20 <= p["valor_total"] <= 31]

        if cercanos:
            for p in sorted(cercanos, key=lambda x: x["valor_total"]):
                print(
                    f"  {p['nombre']:40} | ${p['valor_total']:>10,.2f} | Activo: {'Sí' if p['activo'] else 'No'}"
                )
        else:
            print("  No hay productos en este rango")

        # Resumen final
        print("\n" + "=" * 80)
        print("📋 RESUMEN Y RECOMENDACIONES")
        print("=" * 80 + "\n")

        print(f"✓ Total de productos con valor > 0: {len(productos_con_valor)}")
        print(f"✓ Productos inactivos con stock: {len(inactivos_con_stock)}")
        print(f"✓ Valor de productos inactivos: ${total_inactivos:,.2f}")
        print(f"✓ Productos sin costo: {len(productos_sin_costo)}")

        if total_inactivos == 25.65:
            print(f"\n🎯 ¡SOLUCIÓN ENCONTRADA!")
            print(f"   La diferencia de $25.65 son PRODUCTOS INACTIVOS")
            print(f"   Módulo Inventario: Incluye inactivos")
            print(f"   Módulo IA: Excluye inactivos")
        elif abs(valor_total_ia - 79794.71) < 0.01:
            print(
                f"\n✓ Cálculo IA Backend coincide correctamente: ${valor_total_ia:,.2f}"
            )

        print("\n" + "=" * 80 + "\n")


if __name__ == "__main__":
    analizar_discrepancia()
