#!/usr/bin/env python3
"""
Script para ejecutar la MISMA query SQL que usa inventario.py
y ver qué está devolviendo
"""

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from src.models import db
from src.models.inventario import Producto
from flask import Flask
from config import config
from sqlalchemy import func, text


def debug_sql_query():
    """Debug exacto de la query SQL"""

    app = Flask(__name__)
    app.config.from_object(config["development"])
    db.init_app(app)

    with app.app_context():
        print("\n" + "=" * 80)
        print("🔍 DEBUG EXACTO DE QUERY SQL")
        print("=" * 80 + "\n")

        # ========== QUERY 1: EXACTAMENTE COMO EN INVENTARIO.PY ==========
        print("1️⃣  QUERY EXACTA DE inventario.py:")
        print("-" * 80)
        print(
            """
        valor_total_result = db.session.query(
            func.sum(Producto.stock_actual * Producto.costo_unitario)
        ).scalar()
        """
        )

        valor_total_result = db.session.query(
            func.sum(Producto.stock_actual * Producto.costo_unitario)
        ).scalar()

        valor_total = float(valor_total_result) if valor_total_result else 0.0
        print(f"\n   Resultado: ${valor_total:,.2f}\n")

        # ========== DEBUG: Ver SQL generado ==========
        print("2️⃣  SQL GENERADO (para analizar):")
        print("-" * 80)

        query_obj = db.session.query(
            func.sum(Producto.stock_actual * Producto.costo_unitario)
        )
        print(
            f"   {query_obj.statement.compile(compile_kwargs={'literal_binds': True})}\n"
        )

        # ========== DEBUG: Contar cuántos productos ==========
        print("3️⃣  ESTADÍSTICAS DE PRODUCTOS:")
        print("-" * 80)

        total_productos = Producto.query.count()
        print(f"   Total productos: {total_productos}")

        # Contar productos activos
        productos_activos = Producto.query.filter(Producto.activo == True).count()
        print(f"   Productos activos: {productos_activos}")

        # Contar productos inactivos
        productos_inactivos = Producto.query.filter(Producto.activo == False).count()
        print(f"   Productos inactivos: {productos_inactivos}")

        # Contar productos con stock > 0
        con_stock = Producto.query.filter(Producto.stock_actual > 0).count()
        print(f"   Productos con stock > 0: {con_stock}")

        # Contar productos con costo
        con_costo = Producto.query.filter(Producto.costo_unitario > 0).count()
        print(f"   Productos con costo > 0: {con_costo}\n")

        # ========== DEBUG: Suma parciales ==========
        print("4️⃣  SUMAS PARCIALES:")
        print("-" * 80)

        # Suma solo de activos
        suma_activos = (
            db.session.query(func.sum(Producto.stock_actual * Producto.costo_unitario))
            .filter(Producto.activo == True)
            .scalar()
        )
        suma_activos = float(suma_activos) if suma_activos else 0.0
        print(f"   Suma solo activos: ${suma_activos:,.2f}")

        # Suma solo de inactivos
        suma_inactivos = (
            db.session.query(func.sum(Producto.stock_actual * Producto.costo_unitario))
            .filter(Producto.activo == False)
            .scalar()
        )
        suma_inactivos = float(suma_inactivos) if suma_inactivos else 0.0
        print(f"   Suma solo inactivos: ${suma_inactivos:,.2f}")

        # Suma activos + inactivos
        print(
            f"   Sum(activos) + Sum(inactivos) = ${suma_activos + suma_inactivos:,.2f}"
        )

        # Suma solo con stock > 0
        suma_stock_pos = (
            db.session.query(func.sum(Producto.stock_actual * Producto.costo_unitario))
            .filter(Producto.stock_actual > 0)
            .scalar()
        )
        suma_stock_pos = float(suma_stock_pos) if suma_stock_pos else 0.0
        print(f"   Suma stock > 0: ${suma_stock_pos:,.2f}\n")

        # ========== DEBUG: ¿Hay duplicados? ==========
        print("5️⃣  BÚSQUEDA DE DUPLICADOS:")
        print("-" * 80)

        # Verificar si hay duplicados en la tabla de productos
        from sqlalchemy import func as sql_func

        duplicados_count = (
            db.session.query(Producto.id, sql_func.count(Producto.id).label("count"))
            .group_by(Producto.id)
            .having(sql_func.count(Producto.id) > 1)
            .all()
        )

        if duplicados_count:
            print(f"   ⚠️  Encontrados {len(duplicados_count)} IDs duplicados")
            for item in duplicados_count:
                print(f"      ID: {item[0]} aparece {item[1]} veces")
        else:
            print(f"   ✓ No hay duplicados de ID\n")

        # ========== DEBUG: Listar todos los productos para verificar ==========
        print("6️⃣  VERIFICACIÓN MANUAL (primeros 20 productos):")
        print("-" * 80)

        productos = Producto.query.limit(20).all()
        suma_manual = 0

        print(
            f"{'ID':>3} | {'Nombre':<35} | {'Stock':>8} | {'Costo':>8} | {'Valor':>12} | Activo"
        )
        print("-" * 80)

        for p in productos:
            stock = float(p.stock_actual or 0)
            costo = float(p.costo_unitario or 0)
            valor = stock * costo
            suma_manual += valor

            print(
                f"{p.id:3} | {p.nombre[:35]:<35} | {stock:>8.1f} | ${costo:>7.2f} | ${valor:>11,.2f} | {'✓' if p.activo else '✗'}"
            )

        print(f"\n   Suma acumulada de los primeros 20: ${suma_manual:,.2f}")
        print(f"   Suma total de todos: ${valor_total:,.2f}\n")

        # ========== CONCLUSIÓN ==========
        print("=" * 80)
        print("🎯 ANÁLISIS DE RESULTADOS")
        print("=" * 80 + "\n")

        if abs(valor_total - 79820.36) < 0.01:
            print("❌ La query SQL devuelve: $79,820.36")
            print("✅ Debería devolver: $79,794.71")
            print(f"📊 Diferencia: ${valor_total - 79794.71:,.2f}\n")

            print("🔧 DIAGNÓSTICO:")
            if abs(suma_activos - 79794.71) < 0.01:
                print("   ✅ Solo ACTIVOS suma correcto: $79,794.71")
                print(f"   ⚠️  INACTIVOS están agregando: ${suma_inactivos:,.2f}")
                print(f"   💡 SOLUCIÓN: Filtrar por activo=True en inventario.py")
            else:
                print(f"   Activos: ${suma_activos:,.2f}")
                print(f"   Inactivos: ${suma_inactivos:,.2f}")
                print("   Investigar más...")

        print("\n" + "=" * 80 + "\n")


if __name__ == "__main__":
    debug_sql_query()
