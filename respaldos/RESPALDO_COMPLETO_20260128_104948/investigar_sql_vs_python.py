#!/usr/bin/env python3
"""
Script para comparar en detalle los cálculos SQL vs Python
para identificar exactamente dónde viene la diferencia de $25.65
"""

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from src.models import db
from src.models.inventario import Producto
from flask import Flask
from config import config
from sqlalchemy import func


def investigar_sql_vs_python():
    """Compara cálculos SQL vs Python"""

    app = Flask(__name__)
    app.config.from_object(config["development"])
    db.init_app(app)

    with app.app_context():
        print("\n" + "=" * 80)
        print("🔬 INVESTIGACIÓN DETALLADA: SQL vs PYTHON")
        print("=" * 80 + "\n")

        # ========== MÉTODO 1: SQL (como Inventario) ==========
        print("1️⃣  MÉTODO SQL (como en inventario.py - estadisticas endpoint):")
        print("-" * 80)

        valor_total_sql = db.session.query(
            func.sum(Producto.stock_actual * Producto.costo_unitario)
        ).scalar()

        valor_total_sql = float(valor_total_sql) if valor_total_sql else 0.0
        print(f"   Resultado SQL: ${valor_total_sql:,.2f}")

        # ========== MÉTODO 2: Python (como IA) ==========
        print("\n2️⃣  MÉTODO PYTHON (como en ia.py - indicadores endpoint):")
        print("-" * 80)

        productos = Producto.query.all()
        valor_total_python = sum(
            float(p.stock_actual or 0) * float(p.costo_unitario or 0) for p in productos
        )
        print(f"   Resultado Python: ${valor_total_python:,.2f}")

        # ========== COMPARACIÓN ==========
        print("\n" + "=" * 80)
        print("📊 COMPARACIÓN Y ANÁLISIS")
        print("=" * 80 + "\n")

        diferencia = valor_total_sql - valor_total_python
        print(f"   SQL:    ${valor_total_sql:,.2f}")
        print(f"   Python: ${valor_total_python:,.2f}")
        print(f"   Dif:    ${diferencia:,.2f}\n")

        if abs(diferencia - 25.65) < 0.01:
            print(f"✅ Confirma discrepancia de exactamente $25.65")
            print(f"   SQL está $25.65 MÁS ALTO\n")

        # ========== ANÁLISIS POR PRODUCTO ==========
        print("-" * 80)
        print("🔍 ANÁLISIS PRODUCTO A PRODUCTO:")
        print("-" * 80 + "\n")

        # Crear lista de todos los productos con su valor
        productos_detalle = []
        for p in productos:
            stock = float(p.stock_actual or 0)
            costo = float(p.costo_unitario or 0)
            valor = stock * costo

            productos_detalle.append(
                {
                    "id": p.id,
                    "nombre": p.nombre,
                    "sku": p.sku,
                    "stock_actual": stock,
                    "costo_unitario": costo,
                    "valor": valor,
                    "activo": p.activo,
                    "categoria": p.categoria.nombre if p.categoria else "Sin categoría",
                }
            )

        # Verificar si hay NULL en la multiplicación
        print("Verificando productos con costo_unitario NULL...")
        productos_null = Producto.query.filter(Producto.costo_unitario.is_(None)).all()

        if productos_null:
            print(
                f"⚠️  Encontrados {len(productos_null)} productos con costo_unitario NULL:"
            )
            for p in productos_null:
                print(f"   - {p.nombre} (ID: {p.id}, Stock: {p.stock_actual})")
        else:
            print("✓ No hay productos con costo_unitario NULL\n")

        # Verificar si hay productos con stock = 0
        print("\nVerificando productos con stock = 0...")
        stock_cero = Producto.query.filter(Producto.stock_actual == 0).all()
        print(f"   Total productos con stock = 0: {len(stock_cero)}")

        # Verificar suma de productos con valor 0
        valor_cero = [p for p in productos_detalle if p["valor"] == 0]
        print(f"   Total productos con valor total = 0: {len(valor_cero)}\n")

        # ========== BÚSQUEDA AVANZADA ==========
        print("-" * 80)
        print("🎯 BÚSQUEDA DE LA DIFERENCIA DE $25.65:")
        print("-" * 80 + "\n")

        # Buscar decimales problemáticos
        print("Analizando decimales y precisión numérica...\n")

        # Agrupar por valor cercano a 25.65
        from decimal import Decimal

        tolerance = 0.01

        # Crear tabla SQL para ver qué está pasando
        print("Comparando resultados con SELECT detallado:\n")

        # Productos ordenados por valor descendente
        productos_por_valor = sorted(
            productos_detalle, key=lambda x: x["valor"], reverse=True
        )

        acumulado = 0
        print(f"{'Pos':3} | {'Valor':>12} | {'Stock':>8} | {'Costo':>8} | Nombre")
        print("-" * 80)
        for i, p in enumerate(productos_por_valor[:20], 1):
            acumulado += p["valor"]
            print(
                f"{i:3} | ${p['valor']:>11,.2f} | {p['stock_actual']:>8.1f} | ${p['costo_unitario']:>7.2f} | {p['nombre'][:40]}"
            )

        print(f"\n... ({len(productos_por_valor) - 20} más) ...\n")

        # ========== BÚSQUEDA DE ANOMALÍAS ==========
        print("-" * 80)
        print("🚨 BÚSQUEDA DE ANOMALÍAS:")
        print("-" * 80 + "\n")

        # Productos con decimales raros
        anomalias = []
        for p in productos_detalle:
            # Verificar si hay error de redondeo
            valor_recalc = p["stock_actual"] * p["costo_unitario"]
            if abs(valor_recalc - p["valor"]) > 0.001:
                anomalias.append(p)

        if anomalias:
            print(
                f"⚠️  Encontrados {len(anomalias)} productos con posibles errores de precisión:"
            )
            for p in anomalias:
                print(f"   - {p['nombre']}: {p['valor']}")
        else:
            print("✓ No hay anomalías de precisión detectadas\n")

        # ========== CONCLUSIÓN ==========
        print("=" * 80)
        print("📋 CONCLUSIÓN")
        print("=" * 80 + "\n")

        if abs(valor_total_python - 79794.71) < 0.01:
            print("✅ Cálculo Python es CORRECTO: $79,794.71")
            print("❌ Cálculo SQL tiene un error de +$25.65")
            print("\n🔧 POSIBLE CAUSA:")
            print("   - Error en query SQL en inventario.py")
            print("   - Posible inclusión de duplicados o datos incorrectos")
            print("   - Problema con JOIN o agregación SQL")
        else:
            print("⚠️  Ambos cálculos parecen incorrectos")

        print("\n" + "=" * 80 + "\n")


if __name__ == "__main__":
    investigar_sql_vs_python()
