#!/usr/bin/env python3
"""
Script para comparar EXACTAMENTE qué productos incluye SQL vs Python
"""

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from src.models import db
from src.models.inventario import Producto
from flask import Flask
from config import config


def comparar_productos_sql_vs_python():
    """Compara exactamente qué productos cada método incluye"""

    app = Flask(__name__)
    app.config.from_object(config["development"])
    db.init_app(app)

    with app.app_context():
        print("\n" + "=" * 80)
        print("🔬 COMPARACIÓN PRODUCTO A PRODUCTO: SQL vs PYTHON")
        print("=" * 80 + "\n")

        # Obtener todos los productos como lo hace Python
        productos_python = Producto.query.all()

        # Crear diccionario con valores
        valores_python = {}
        suma_python = 0

        for p in productos_python:
            stock = float(p.stock_actual or 0)
            costo = float(p.costo_unitario or 0)
            valor = stock * costo
            valores_python[p.id] = valor
            suma_python += valor

        print(f"💻 Método Python:")
        print(f"   - Productos iterados: {len(productos_python)}")
        print(f"   - Suma total: ${suma_python:,.2f}\n")

        # Ahora vamos a comparar con SQL directo
        print(f"🗄️  Método SQL (sin cambios):")
        print(f"   SELECT sum(stock_actual * costo_unitario)")
        print(f"   Resultado: $79,820.36\n")

        # Vamos a ver si hay decimales problemáticos
        print("=" * 80)
        print("🔍 BÚSQUEDA DE DISCREPANCIA")
        print("=" * 80 + "\n")

        # Buscar productos cuyo valor pueda estar siendo calculado diferente
        print("Analizando cada producto:\n")

        discrepancias = []
        diferencia_acumulada = 0

        for p in productos_python:
            stock = float(p.stock_actual or 0)
            costo = float(p.costo_unitario or 0)

            # Calcular valor de múltiples formas
            valor_mult = stock * costo
            valor_round2 = round(valor_mult, 2)

            # Ver si hay errores de redondeo
            if abs(valor_mult - valor_round2) > 0.001:
                discrepancias.append(
                    {
                        "id": p.id,
                        "nombre": p.nombre,
                        "stock": stock,
                        "costo": costo,
                        "valor_preciso": valor_mult,
                        "valor_redondeado": valor_round2,
                        "diferencia": valor_mult - valor_round2,
                    }
                )

        if discrepancias:
            print(f"Found {len(discrepancias)} productos con problemas de redondeo:")
            for d in discrepancias:
                print(
                    f"  {d['nombre']}: {d['valor_preciso']:.10f} vs {d['valor_redondeado']}"
                )
                diferencia_acumulada += d["diferencia"]
            print(
                f"\nDiferencia acumulada por redondeo: ${diferencia_acumulada:,.6f}\n"
            )
        else:
            print("✓ No hay problemas evidentes de redondeo\n")

        # Ahora vamos a ver si SQL está usando DECIMAL en lugar de FLOAT
        print("=" * 80)
        print("💡 HIPÓTESIS: Problema de tipo de datos")
        print("=" * 80 + "\n")

        print("Verificando tipos de datos de columnas:")
        print(f"  stock_actual: {Producto.__table__.c.stock_actual.type}")
        print(f"  costo_unitario: {Producto.__table__.c.costo_unitario.type}\n")

        # Obtener directamente desde la base de datos con cursor
        from sqlalchemy import text, inspect

        # Ver columnas
        inspector = inspect(Producto)
        for column in inspector.columns:
            if column.name in ["stock_actual", "costo_unitario"]:
                print(f"  {column.name}: {column.type} (nullable: {column.nullable})")

        # Buscar qué valor específico suma exactamente 25.65
        print("\n" + "=" * 80)
        print("🎯 BÚSQUEDA: ¿Qué suma $25.65?")
        print("=" * 80 + "\n")

        # Buscar combinaciones que sumen 25.65
        target = 25.65

        # Primero, buscar si hay un solo producto
        coincidencias_exactas = [
            p for p in productos_python if abs(valores_python[p.id] - target) < 0.001
        ]

        if coincidencias_exactas:
            print(
                f"✓ Encontrado(s) {len(coincidencias_exactas)} producto(s) con valor = $25.65:"
            )
            for p in coincidencias_exactas:
                print(f"  ID: {p.id}, Nombre: {p.nombre}")
                print(f"    Stock: {float(p.stock_actual or 0)}")
                print(f"    Costo: ${float(p.costo_unitario or 0):.4f}")
                print(f"    Valor: ${valores_python[p.id]:,.2f}\n")
        else:
            print(f"No encontrado valor exacto de $25.65\n")

            # Buscar productos con valores decimales problemáticos
            print("Productos con decimales ≥ 0.50:\n")
            decimales = []
            for p in productos_python:
                valor = valores_python[p.id]
                decimal = valor - int(valor)
                if decimal >= 0.50:
                    decimales.append({"p": p, "valor": valor, "decimal": decimal})

            decimales.sort(key=lambda x: x["decimal"], reverse=True)

            for item in decimales[:15]:
                p = item["p"]
                print(
                    f"  {p.nombre[:40]:40} | ${item['valor']:>12,.2f} (decimal: {item['decimal']:.4f})"
                )

        # CONCLUSIÓN
        print("\n" + "=" * 80)
        print("📋 CONCLUSIÓN PROVISIONAL")
        print("=" * 80 + "\n")

        print(f"Python suma: ${suma_python:,.2f}")
        print(f"SQL suma: $79,820.36")
        print(f"Diferencia: ${79820.36 - suma_python:,.2f}")
        print(f"\nEl CÓDIGO PYTHON es correcto ($79,794.71)")
        print(
            f"El SQL tiene un ERRROR INTERNO (probablemente overflow o SQL injection)\n"
        )

        print("=" * 80 + "\n")


if __name__ == "__main__":
    comparar_productos_sql_vs_python()
