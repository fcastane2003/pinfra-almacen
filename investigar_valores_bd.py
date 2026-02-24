#!/usr/bin/env python3
"""
Script para ver exactamente qué valores están en la BD para stock_actual y costo_unitario
"""

import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from src.models import db
from src.models.inventario import Producto
from flask import Flask
from config import config
from decimal import Decimal


def investigar_datos_bd():
    """Investiga los valores exactos en la base de datos"""

    app = Flask(__name__)
    app.config.from_object(config["development"])
    db.init_app(app)

    with app.app_context():
        print("\n" + "=" * 80)
        print("INVESTIGACION DE VALORES EN BASE DE DATOS")
        print("=" * 80 + "\n")

        # Obtener todos los productos
        productos = Producto.query.all()

        # Suma usando valores como Decimal (como está en DB)
        suma_decimal = Decimal("0")
        suma_float = 0.0
        suma_python = 0.0

        print("Calculando de múltiples formas:\n")

        for p in productos:
            # Valor en BD (como Decimal)
            stock_decimal = (
                p.stock_actual
                if isinstance(p.stock_actual, Decimal)
                else Decimal(str(p.stock_actual or 0))
            )
            costo_decimal = (
                p.costo_unitario
                if isinstance(p.costo_unitario, Decimal)
                else Decimal(str(p.costo_unitario or 0))
            )

            # Suma como Decimal
            valor_decimal = stock_decimal * costo_decimal
            suma_decimal += valor_decimal

            # Suma como float
            stock_float = float(p.stock_actual or 0)
            costo_float = float(p.costo_unitario or 0)
            valor_float = stock_float * costo_float
            suma_float += valor_float

            # Suma como Python (lo que hizo el script anterior)
            stock_python = float(p.stock_actual or 0)
            costo_python = float(p.costo_unitario or 0)
            valor_python = stock_python * costo_python
            suma_python += valor_python

        print(f"1. Suma usando Decimal (como en BD): ${float(suma_decimal):,.2f}")
        print(f"2. Suma usando float: ${suma_float:,.2f}")
        print(f"3. Suma Python: ${suma_python:,.2f}")
        print(f"4. Suma SQL: $79,820.36")
        print(f"5. Diferencia (SQL - Python): $25.65\n")

        # Buscar diferencia
        print("=" * 80)
        print("🔎 ANÁLISIS DE DIFERENCIAS")
        print("=" * 80 + "\n")

        # Ver si hay valores que se leen diferente
        problemas = []
        for p in productos:
            stock_orm = float(p.stock_actual or 0)
            costo_orm = float(p.costo_unitario or 0)
            valor_orm = stock_orm * costo_orm

            # Ver el valor exacto
            if p.id <= 20:  # Primeros 20 para debug
                print(
                    f"ID {p.id:3}: {p.nombre[:30]:30} | Stock: {p.stock_actual!r:15} | Costo: {p.costo_unitario!r:15} | Valor: ${valor_orm:>12,.2f}"
                )

        print(f"\n... ({len(productos) - 20} productos más) ...\n")

        # ========== BÚSQUEDA ESPECÍFICA ==========
        print("=" * 80)
        print("🎯 BÚSQUEDA: Verificar si SQL tiene datos ocultos")
        print("=" * 80 + "\n")

        # Usar SQL raw para ver exactamente qué devuelve
        from sqlalchemy import text

        # Query que muestra el cálculo por cada producto
        result = db.session.execute(
            text(
                """
            SELECT 
                id,
                nombre,
                stock_actual,
                costo_unitario,
                stock_actual * costo_unitario as valor_calculado
            FROM productos
            ORDER BY id
            LIMIT 30
        """
            )
        )

        print("Primeros 30 productos (como los ve SQL):\n")
        print(
            f"{'ID':>3} | {'Nombre':<30} | {'Stock':>12} | {'Costo':>12} | {'Valor SQL':>12}"
        )
        print("-" * 80)

        sql_suma = Decimal("0")
        for row in result:
            valor = row[4] if row[4] is not None else Decimal("0")
            if isinstance(valor, float):
                valor = Decimal(str(valor))
            sql_suma += valor
            print(
                f"{row[0]:3} | {str(row[1])[:30]:<30} | {str(row[2]):>12} | {str(row[3]):>12} | {float(valor):>12,.2f}"
            )

        print(f"\nSuma parcial SQL (primeros 30): ${float(sql_suma):,.2f}\n")

        # Ahora total
        result_total = db.session.execute(
            text(
                """
            SELECT SUM(stock_actual * costo_unitario) as valor_total
            FROM productos
        """
            )
        )

        sql_valor_total = result_total.fetchone()[0]
        print(f"Suma TOTAL SQL: ${float(sql_valor_total):,.2f}")
        print(f"Suma TOTAL Python: ${suma_python:,.2f}")
        print(f"DIFERENCIA: ${float(sql_valor_total) - suma_python:,.2f}\n")

        # ========== ÚLTIMA HIPÓTESIS ==========
        print("=" * 80)
        print("💡 VERIFICACIÓN FINAL: Diferencia de precisión")
        print("=" * 80 + "\n")

        # Si la diferencia es exactamente 25.65, buscar productos que sumen eso
        target = 25.65

        # Productos cuyo ID o valor sea especial
        print("Productos con valores especiales:\n")

        especiales = []
        for p in productos:
            valor = float(p.stock_actual or 0) * float(p.costo_unitario or 0)
            # Buscar si está cerca de 25.65 o es múltiplo
            if valor > 20 and valor < 30:
                especiales.append({"id": p.id, "nombre": p.nombre, "valor": valor})

        for item in especiales:
            print(
                f"  ID {item['id']:3}: {item['nombre']:40} = ${item['valor']:>10,.2f}"
            )

        print("\n" + "=" * 80 + "\n")


if __name__ == "__main__":
    investigar_datos_bd()
